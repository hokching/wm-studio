# Hosting WM Studio on Cloudflare Pages (\$0/month)

WM Studio can be exported as a self-contained static web app (2D MapLibre GL map, 3D WebGL Globe, all 12 searchable map layers, all 16 intelligence panels including the [6 built-in analytics modules](analytics-modules.md), `⌘K` search, run switcher, Operations catalog, Stored Runs inspector, and Reference Docs) and hosted always-on for free on **Cloudflare Pages**.

- **Zero external Python dependencies** — built with pure Python 3.11+ stdlib (`wmcollect export-static`).
- **Zero CDN dependencies for 2D/3D engines** — `maplibre-gl`, `globe.gl`, and the Earth textures are served directly from `/static/vendor/`.
- **Read-only on the edge** — live on-demand fetching from the browser is disabled on Cloudflare Pages; fresh snapshots are collected via GitHub Actions or locally.

---

## 1. Local Static Export & Preview

Generate `dist/` from your stored snapshots and local product analogues (does not hit the network or call `api.worldmonitor.app`):

```bash
# Full static export (~42 MiB, includes raw per-operation JSON drill-down in Stored Runs)
PYTHONPATH=src python3 -m wmcollect export-static --out dist

# Compact static export (~6 MiB, omits per-operation raw JSON bodies)
PYTHONPATH=src python3 -m wmcollect export-static --out dist --no-run-bodies

# Serve locally with any static HTTP server
python3 -m http.server -d dist 8080
```

`dist/` is gitignored and includes Cloudflare Pages `_headers` (security headers + long-lived cache for `/static/vendor/*`) and `_redirects`.

---

## 2. One-Time Cloudflare Pages + GitHub Actions Setup

1. **Create a Cloudflare Pages project** (Direct Upload):
   - In the Cloudflare Dashboard, open **Workers & Pages → Create → Pages → Upload assets**.
   - Name the project `wm-studio` (or another name of your choice).
2. **Create a scoped Cloudflare API token:**
   - Go to **My Profile → API Tokens → Create Token → Custom token**.
   - Permission: `Account` → `Cloudflare Pages` → `Edit`.
   - Copy your **Account ID** from the right sidebar of the Cloudflare Dashboard.
3. **Add GitHub Repository Secrets:**
   - In `hokching/wm-studio` on GitHub, go to **Settings → Secrets and variables → Actions**.
   - Add two **Secrets**:
     - `CLOUDFLARE_API_TOKEN`
     - `CLOUDFLARE_ACCOUNT_ID`
   - *(Optional)* Add a **Variable** `CF_PAGES_PROJECT` if your Cloudflare Pages project name is not `wm-studio`.
4. **Deploy:**
   - Open the **Actions** tab → **Deploy WM Studio to Cloudflare Pages** → **Run workflow**.
   - Leave `collect_fresh` unchecked to publish the currently committed snapshots immediately, or check `collect_fresh` to run `wmcollect run && wmcollect products` before exporting.

---

## 3. Password-Protected Web Refresh Button (`/api/trigger`)

WM Studio includes a server-side Cloudflare Pages Function at `functions/api/trigger.js` (automatically deployed alongside `dist/` by Wrangler). It lets you trigger **`fast`**, **`slow`**, or **`all`** GitHub Actions fetches directly from the **`↻ Refresh`** button in the dashboard header using a password you choose — no Cloudflare Zero Trust required.

1. **Create a fine-grained GitHub Personal Access Token:**
   - Open GitHub → **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
   - **Repository access:** Only select repositories → `hokching/wm-studio`.
   - **Permissions → Repository permissions:** **Actions: Read and write** (no other permissions needed).
   - Copy the generated token.
2. **Add two encrypted secrets in Cloudflare Pages:**
   - Open **Cloudflare Dashboard → Workers & Pages → `wm-studio` → Settings → Variables and Secrets → Add** (under **Production**):
     - `TRIGGER_PASSWORD` *(Type: Secret)* — any strong password you want to enter in the Refresh modal.
     - `GITHUB_DISPATCH_TOKEN` *(Type: Secret)* — the fine-grained GitHub PAT from step 1.
   - *(Optional Variables if forked/renamed: `GITHUB_REPO`, `GITHUB_WORKFLOW`, `GITHUB_REF`.)*
3. **Trigger from the web app:**
   - Click **`↻ Refresh`** in the top-right header on `wm-studio-4uk.pages.dev`, pick `Fast`, `Slow`, or `All`, enter your `TRIGGER_PASSWORD`, and click **Start Fetch**. The modal automatically polls GitHub Actions until the new snapshot is deployed.

---

## 4. Optional Free Login Protection (Cloudflare Access)

If you also want to require login before viewing the dashboard itself, you can optionally protect your deployment URL with **Cloudflare Zero Trust Access** (Free tier covers up to 50 users):

1. Open **Cloudflare Zero Trust → Access → Applications → Add an application → Self-hosted**.
2. Set the **Application domain** to your Pages domain (e.g. `wm-studio-4uk.pages.dev` or a custom subdomain).
3. Add an **Allow** policy matching **Emails** = your personal email address (uses a one-time PIN sent to your email — no external identity provider required).
4. Save. Every request to `/` and `/api/*` will require your verified Cloudflare Access session before Cloudflare serves any static file.

---

## 5. Optional Scheduled Refreshes

Automatic scheduled fetching is disabled by default in `.github/workflows/deploy-cloudflare-pages.yml` so GitHub Actions does not run live upstream requests unexpectedly. To enable a polite daily refresh at **08:00 HKT (00:00 UTC)**, uncomment the `schedule:` block in `.github/workflows/deploy-cloudflare-pages.yml`.
