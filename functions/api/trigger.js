/**
 * Cloudflare Pages Function: POST /api/trigger
 *
 * Password-protected proxy that dispatches the GitHub Actions collector workflow
 * (deploy-cloudflare-pages.yml) and polls recent run status without ever exposing
 * the GitHub PAT or trigger password to browsers.
 *
 * Required Cloudflare Pages Production Secrets (Settings -> Variables and Secrets):
 *   - TRIGGER_PASSWORD       : Strong password you choose for web refreshes.
 *   - GITHUB_DISPATCH_TOKEN  : Fine-grained GitHub PAT with ONLY "Actions: Read and write"
 *                              on your repository (e.g. hokching/wm-studio).
 *
 * Optional Cloudflare Pages Variables:
 *   - GITHUB_REPO            : Defaults to "hokching/wm-studio"
 *   - GITHUB_WORKFLOW        : Defaults to "deploy-cloudflare-pages.yml"
 *   - GITHUB_REF             : Defaults to "main"
 */

const ALLOWED_OP_SETS = new Set(["fast", "slow", "all"]);

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store, max-age=0",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

async function sha256Bytes(text) {
  const encoded = new TextEncoder().encode(String(text || ""));
  const digest = await crypto.subtle.digest("SHA-256", encoded);
  return new Uint8Array(digest);
}

async function verifyPassword(provided, expected) {
  if (!provided || !expected) return false;
  const a = await sha256Bytes(provided);
  const b = await sha256Bytes(expected);
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i += 1) {
    diff |= a[i] ^ b[i];
  }
  return diff === 0;
}

function githubHeaders(token) {
  return {
    Authorization: `Bearer ${token}`,
    Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "wm-studio-cloudflare-pages-trigger",
    "Content-Type": "application/json",
  };
}

export async function onRequestGet() {
  return jsonResponse(
    { ok: false, error: "Use POST /api/trigger with JSON body { password, action }." },
    405
  );
}

export async function onRequestPost(context) {
  const env = context.env || {};
  const expectedPassword = String(env.TRIGGER_PASSWORD || "").trim();
  const githubToken = String(env.GITHUB_DISPATCH_TOKEN || "").trim();
  const repo = String(env.GITHUB_REPO || "hokching/wm-studio").trim();
  const workflow = String(env.GITHUB_WORKFLOW || "deploy-cloudflare-pages.yml").trim();
  const ref = String(env.GITHUB_REF || "main").trim();

  if (!expectedPassword || !githubToken) {
    return jsonResponse(
      {
        ok: false,
        configured: false,
        error:
          "Web trigger is not configured yet. Add TRIGGER_PASSWORD and GITHUB_DISPATCH_TOKEN as encrypted secrets in Cloudflare Pages -> Settings -> Variables and Secrets.",
      },
      503
    );
  }

  let body;
  try {
    body = await context.request.json();
  } catch (_err) {
    return jsonResponse({ ok: false, error: "Invalid JSON request body." }, 400);
  }

  const providedPassword = typeof body?.password === "string" ? body.password : "";
  const valid = await verifyPassword(providedPassword, expectedPassword);
  if (!valid) {
    return jsonResponse({ ok: false, error: "Incorrect password." }, 401);
  }

  const action = typeof body?.action === "string" ? body.action.trim().toLowerCase() : "dispatch";
  const actionsUrl = `https://github.com/${repo}/actions/workflows/${workflow}`;

  if (action === "status") {
    const runsUrl = `https://api.github.com/repos/${repo}/actions/workflows/${encodeURIComponent(workflow)}/runs?per_page=3`;
    const ghRes = await fetch(runsUrl, {
      method: "GET",
      headers: githubHeaders(githubToken),
    });
    if (!ghRes.ok) {
      return jsonResponse(
        { ok: false, error: `GitHub status query failed (HTTP ${ghRes.status}).` },
        502
      );
    }
    const data = await ghRes.json();
    const runs = (data.workflow_runs || []).map((run) => ({
      id: run.id,
      status: run.status,
      conclusion: run.conclusion,
      created_at: run.created_at,
      updated_at: run.updated_at,
      html_url: run.html_url,
      event: run.event,
    }));
    return jsonResponse({ ok: true, actions_url: actionsUrl, runs }, 200);
  }

  if (action !== "dispatch") {
    return jsonResponse({ ok: false, error: "Unsupported action. Use 'dispatch' or 'status'." }, 400);
  }

  const opSet = typeof body?.op_set === "string" ? body.op_set.trim().toLowerCase() : "fast";
  if (!ALLOWED_OP_SETS.has(opSet)) {
    return jsonResponse(
      { ok: false, error: "Invalid op_set. Expected 'fast', 'slow', or 'all'." },
      400
    );
  }

  const includeBodies = body?.include_run_bodies === false ? "false" : "true";
  const dispatchUrl = `https://api.github.com/repos/${repo}/actions/workflows/${encodeURIComponent(workflow)}/dispatches`;
  const ghRes = await fetch(dispatchUrl, {
    method: "POST",
    headers: githubHeaders(githubToken),
    body: JSON.stringify({
      ref,
      inputs: {
        collect_fresh: "true",
        op_set: opSet,
        include_run_bodies: includeBodies,
      },
    }),
  });

  if (ghRes.status !== 204 && !ghRes.ok) {
    let ghMessage = "";
    try {
      const errJson = await ghRes.json();
      ghMessage = errJson?.message ? ` (${errJson.message})` : "";
    } catch (_e) {
      ghMessage = "";
    }
    return jsonResponse(
      {
        ok: false,
        error: `GitHub workflow dispatch failed with HTTP ${ghRes.status}${ghMessage}.`,
      },
      502
    );
  }

  return jsonResponse(
    {
      ok: true,
      dispatched: true,
      op_set: opSet,
      include_run_bodies: includeBodies === "true",
      triggered_at_utc: new Date().toISOString().replace(/\.\d{3}Z$/, "Z"),
      actions_url: actionsUrl,
    },
    202
  );
}
