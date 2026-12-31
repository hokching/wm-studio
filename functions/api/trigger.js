/**
 * Cloudflare Pages Function: POST /api/trigger
 *
 * Password-protected proxy that dispatches the GitHub Actions collector workflow
 * (deploy-cloudflare-pages.yml) and polls recent run status without ever exposing
 * the GitHub PAT or trigger password to browsers.
 *
 * Supports once-per-HTTP-session authentication via an HMAC-SHA256 signed
 * HttpOnly session cookie (wm_trigger_session, Path=/api/trigger, SameSite=Strict).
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
const SESSION_COOKIE_NAME = "wm_trigger_session";
const SESSION_MAX_SECONDS = 12 * 60 * 60; // 12h server-side cap (cookie itself is browser-session scoped)

function jsonResponse(payload, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store, max-age=0",
      "X-Content-Type-Options": "nosniff",
      ...extraHeaders,
    },
  });
}

function bytesEqual(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i += 1) {
    diff |= a[i] ^ b[i];
  }
  return diff === 0;
}

async function sha256Bytes(text) {
  const encoded = new TextEncoder().encode(String(text || ""));
  const digest = await crypto.subtle.digest("SHA-256", encoded);
  return new Uint8Array(digest);
}

async function verifyPassword(provided, expected) {
  if (!provided || !expected) return false;
  const [a, b] = await Promise.all([sha256Bytes(provided), sha256Bytes(expected)]);
  return bytesEqual(a, b);
}

function toBase64Url(bytes) {
  let bin = "";
  for (let i = 0; i < bytes.length; i += 1) bin += String.fromCharCode(bytes[i]);
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function fromBase64Url(str) {
  try {
    const padded = str.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((str.length + 3) % 4);
    const bin = atob(padded);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i += 1) out[i] = bin.charCodeAt(i);
    return out;
  } catch (_e) {
    return null;
  }
}

async function hmacSign(secret, message) {
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(`wm-trigger-session-v1:${secret}`),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(message));
  return new Uint8Array(sig);
}

async function createSessionToken(secret, nowSec = Math.floor(Date.now() / 1000)) {
  const exp = nowSec + SESSION_MAX_SECONDS;
  const payload = String(exp);
  const sig = await hmacSign(secret, payload);
  return `${payload}.${toBase64Url(sig)}`;
}

async function verifySessionToken(token, secret, nowSec = Math.floor(Date.now() / 1000)) {
  if (!token || !secret || typeof token !== "string") return false;
  const dot = token.indexOf(".");
  if (dot <= 0) return false;
  const payload = token.slice(0, dot);
  const sigB64 = token.slice(dot + 1);
  if (!/^\d+$/.test(payload) || !sigB64) return false;
  const exp = Number(payload);
  if (!Number.isFinite(exp) || exp <= nowSec) return false;
  const providedSig = fromBase64Url(sigB64);
  if (!providedSig) return false;
  const expectedSig = await hmacSign(secret, payload);
  return bytesEqual(providedSig, expectedSig);
}

function readCookie(request, name) {
  const raw = request.headers.get("Cookie") || "";
  for (const part of raw.split(";")) {
    const idx = part.indexOf("=");
    if (idx === -1) continue;
    if (part.slice(0, idx).trim() === name) {
      return part.slice(idx + 1).trim();
    }
  }
  return "";
}

function buildCookieHeader(request, value, { clear = false } = {}) {
  const isHttps = (() => {
    try {
      return new URL(request.url).protocol === "https:";
    } catch (_e) {
      return true;
    }
  })();
  const parts = [
    `${SESSION_COOKIE_NAME}=${clear ? "" : value}`,
    "Path=/api/trigger",
    "HttpOnly",
    "SameSite=Strict",
  ];
  if (isHttps) parts.push("Secure");
  if (clear) parts.push("Max-Age=0");
  return parts.join("; ");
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
    { ok: false, error: "Use POST /api/trigger with JSON body { action, password? }." },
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

  const action = typeof body?.action === "string" ? body.action.trim().toLowerCase() : "dispatch";
  const cookieToken = readCookie(context.request, SESSION_COOKIE_NAME);
  const hasValidSession = await verifySessionToken(cookieToken, expectedPassword);

  if (action === "session") {
    return jsonResponse({ ok: true, authenticated: hasValidSession }, 200);
  }

  if (action === "logout") {
    return jsonResponse(
      { ok: true, authenticated: false },
      200,
      { "Set-Cookie": buildCookieHeader(context.request, "", { clear: true }) }
    );
  }

  let setCookieHeader = "";
  if (!hasValidSession) {
    const providedPassword = typeof body?.password === "string" ? body.password : "";
    const validPassword = await verifyPassword(providedPassword, expectedPassword);
    if (!validPassword) {
      return jsonResponse(
        { ok: false, authenticated: false, error: "Incorrect password." },
        401,
        cookieToken ? { "Set-Cookie": buildCookieHeader(context.request, "", { clear: true }) } : {}
      );
    }
    const freshToken = await createSessionToken(expectedPassword);
    setCookieHeader = buildCookieHeader(context.request, freshToken);
  }

  const authHeaders = setCookieHeader ? { "Set-Cookie": setCookieHeader } : {};
  const actionsUrl = `https://github.com/${repo}/actions/workflows/${workflow}`;

  if (action === "status") {
    const runsUrl = `https://api.github.com/repos/${repo}/actions/workflows/${encodeURIComponent(workflow)}/runs?per_page=3`;
    const ghRes = await fetch(runsUrl, {
      method: "GET",
      headers: githubHeaders(githubToken),
    });
    if (!ghRes.ok) {
      return jsonResponse(
        { ok: false, authenticated: true, error: `GitHub status query failed (HTTP ${ghRes.status}).` },
        502,
        authHeaders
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
    return jsonResponse({ ok: true, authenticated: true, actions_url: actionsUrl, runs }, 200, authHeaders);
  }

  if (action !== "dispatch") {
    return jsonResponse(
      { ok: false, error: "Unsupported action. Use 'dispatch', 'status', 'session', or 'logout'." },
      400,
      authHeaders
    );
  }

  const opSet = typeof body?.op_set === "string" ? body.op_set.trim().toLowerCase() : "fast";
  if (!ALLOWED_OP_SETS.has(opSet)) {
    return jsonResponse(
      { ok: false, error: "Invalid op_set. Expected 'fast', 'slow', or 'all'." },
      400,
      authHeaders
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
        authenticated: true,
        error: `GitHub workflow dispatch failed with HTTP ${ghRes.status}${ghMessage}.`,
      },
      502,
      authHeaders
    );
  }

  return jsonResponse(
    {
      ok: true,
      authenticated: true,
      dispatched: true,
      op_set: opSet,
      include_run_bodies: includeBodies === "true",
      triggered_at_utc: new Date().toISOString().replace(/\.\d{3}Z$/, "Z"),
      actions_url: actionsUrl,
    },
    202,
    authHeaders
  );
}
