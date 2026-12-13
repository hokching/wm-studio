# API key requirements for the WorldMonitor collector's key-required sources

Research for Andrew's question (11 Dec 2026, 5:51 PM HKT): "Is it possible to get the necessary keys for those cases that need one? Do you need to have access to an email inbox in order to do so?"

All pages were checked on 11 Dec 2026, between about 5:52 and 6:30 PM HKT. This was research only. Nothing was signed up for, no form was submitted, no account was created, no key was requested, and nobody was contacted. Copies of the fetched pages are in `/workspace/handoff/key-research/pages/`.

## Scope and counts

- `COVERAGE.md` lists **33** environment variables in "Keys that would unlock or extend sources", not 31.
- **31** of those variables are attached to the 62 `implemented_needs_key` operations.
- RELIEFWEB_APPNAME is the remaining variable: its two operations (ListClimateDisasters, ListClimateNews) already have status `fetched`. It is still covered below because it is in the table.
- About the operation counts: the COVERAGE table counts operations per variable, including operations that fetched without the key. So some table counts are higher than the number of operations still waiting: FRED 10 listed / 4 waiting, CoinGecko 6 / 5, EIA 6 / 5, Finnhub 5 / 4, ReliefWeb 2 / 0.
- The 62 waiting operations are spread over 28 providers (31 variables, because Amadeus, Reddit and Copernicus each use a client ID and a secret).

## Table

"Inbox?" means whether a confirmation email, code, or the key itself has to be received by email, according to the official page.

| # | Variable(s) | Waiting ops | Access | Signup requirements found | Secret or identifier | Keyless alternative shown in official docs | Email needed? | Sources |
|---|---|---:|---|---|---|---|---|---|
| 1 | FRED_API_KEY | 4 (10 listed) | Free, self-service | Free FRED account: "only a valid email address and password". The account is "activated immediately after submitting the form". You must be logged in to request a key. | Secret key | Not checked | Email address entered. No confirmation step is mentioned. | fred.stlouisfed.org/docs/api/api_key.html; fred.stlouisfed.org/help/account/fred-account-features/register/ |
| 2 | COINGECKO_API_KEY | 5 (6 listed) | Free Demo plan (self-service); paid plans from $35/mo | Account via Google or email. The page says: "You will receive an email with instructions for how to confirm your email address". | Secret key | Yes. CoinGecko documents a "Keyless Public API" (about 5 calls/min, not for production). It includes /coins/markets and /coins/categories. | Yes, confirmation email | coingecko.com/en/api/pricing; docs.coingecko.com/docs/setting-up-your-api-key; docs.coingecko.com/docs/keyless-public-api |
| 3 | EIA_API_KEY | 5 (6 listed) | Free, self-service | Form: first name, last name, email, category. "Your API key will be sent to your email address". | Secret key | Yes. "An API key is not required to use the bulk download facility." | Yes, key delivered by email | eia.gov/opendata/register.php |
| 4 | FINNHUB_API_KEY | 4 (5 listed) | Free key ("Get your free API key"); paid tiers exist | The register page is JS-rendered. Its bundle shows name, email and password fields plus a Cloudflare Turnstile check. | Secret key | Not checked | Email address entered. Whether a verification email is sent is **unverified**. | finnhub.io/register |
| 5 | ALPHAVANTAGE_API_KEY | 4 | Free key (25 requests/day); premium available | Form: user type, organization, email. | Secret key | Not checked | Email address entered. Delivery method **unverified**. | alphavantage.co/support/#api-key |
| 6-7 | AMADEUS_CLIENT_ID / AMADEUS_CLIENT_SECRET | 4 | **No longer issued.** Self-service deprecated. | developers.amadeus.com/self-service now returns 301 to the homepage. Amadeus's official GitHub repo amadeus4dev/developer-guides says "The Amadeus for Developers Self-Service offer has been deprecated." Trade press (PhocusWire, 9 Feb 2026) reports decommissioning on 17 Jul 2026. Only Enterprise remains, by request/contract. | n/a | Not checked | n/a | github.com/amadeus4dev/developer-guides (README); amadeus.com statement (archive 19 Aug 2026, says Enterprise remains available) |
| 8 | UN_COMTRADE_API_KEY | 4 | Free, self-service (500 API calls/day); Premium paid | Register with email, or sign in with Google. Email signup: "Check your inbox for the verification code". Then generate the key in My API Portal. | Secret subscription key | Bulk files are listed, but the subscriptions page marks bulk files as Premium. | Yes, verification code by email | uncomtrade.org/docs/how-to-create-an-account/; uncomtrade.org/docs/api-subscription-keys/; comtrade.un.org/en/subscriptions |
| 9 | WTO_SUBSCRIPTION_KEY | 4 | Free, self-service ("It is free.") | Register on the developer portal and subscribe to the Standard product. The key appears on the profile page. | Secret subscription key | Not checked | Email address presumably entered. Email confirmation **unverified** (the signup form is JS-rendered). | apiportal.wto.org; timeseries.wto.org user guide |
| 10 | CLOUDFLARE_API_TOKEN | 3 | Free (Radar API is free) | Cloudflare account: email + password. "Cloudflare will automatically send an email to your address to verify that email address." Then create a custom token with Account > Radar: Read. | Secret token | Not checked | Yes, verification email | developers.cloudflare.com/radar/get-started/first-request/; developers.cloudflare.com/fundamentals/account/create-account/ |
| 11 | HDX_APP_IDENTIFIER | 2 | No signup | "simply a base64 encoded version of a user supplied application name and email address". It can be generated with /encode_app_identifier. | **Identifier, not a secret** | Not checked | Email address is encoded into the identifier. No email is sent, as far as the docs show. | hapi.humdata.org/docs |
| 12 | IOM_DTM_API_KEY | 2 | Free, self-service (per DTM's official package docs) | DTM Developer Portal account "with personal details such as name, email, job title, and organization", then subscribe to API-V3. The key is shown under Profile. | Secret subscription key | Not checked | Email address entered. Email confirmation **unverified**. | dtm.iom.int/data-and-analysis/dtm-api; github.com/Displacement-Tracking-Matrix/dtmapi (official README) |
| 13 | NASA_FIRMS_MAP_KEY | 2 | Free, self-service | "sign up for free MAP_KEY using your email. The key will be sent to your email." | Secret key | Rolling CSV files are said to be public (third-party sources only). **Unverified**: the FIRMS pages needed JavaScript and returned empty. | Yes, key delivered by email | firms.modaps.eosdis.nasa.gov/api/map_key/ |
| 14 | OPENAQ_API_KEY | 2 | Free, self-service | Sign up at explore.openaq.org/register: full name, email, password. The key is in account settings. | Secret key | The docs mention an Open Data on AWS S3 archive (not checked further). | Email address entered. Verification **unverified**. | docs.openaq.org/using-the-api/api-key; explore.openaq.org/register |
| 15-16 | REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET | 2 | **Approval required** | Responsible Builder Policy (updated 5 Oct 2026): "You must request access and get explicit approval before accessing any Reddit data through our API". Commercial use needs written approval. developers.reddit.com/app-registration: from 12 Jan 2027 Reddit will remove access for unregistered apps, and "Remaining public API access will end in March 2027". A third-party blog says new requests stopped on 31 Oct 2026 (**unverified**). | Secret OAuth credentials | No | A Reddit account is needed. Email details **unverified**. | support.reddithelp.com Responsible Builder Policy; developers.reddit.com/app-registration |
| 17 | RELIEFWEB_APPNAME | 0 waiting (2 listed, both fetched) | Free, **but pre-approved** | "Every API URL needs a pre-approved appname". Request it with a form. "ReliefWeb reviews requests and replies by email." The form asks for name, organization, email and purpose, and says "Only official email addresses provided by your organization will be considered. Requests from Gmails, yahoo, hotmail etc will not be processed". Reply within two business days. | **Identifier (app name), not a secret**, but gated | Not checked | Yes, reply by email. An organizational email is required. | apidoc.reliefweb.int; the linked Google Form (viewed only) |
| 18 | WINDY_API_KEY | 2 | Free tier; Professional €9,990/year | The key is created "as part of their User registration" on the Windy site, so a Windy account is needed. | Secret key | No | **Unverified** whether Windy requires email confirmation | api.windy.com/webcams/docs; api.windy.com/webcams/pricing; Windy Webcams API terms |
| 19 | AISSTREAM_API_KEY | 1 | **Being discontinued** | "aisstream.io will be deprecated and shut down on December 31, 2026 (UTC)". "API key creation is currently disabled." | Secret key | No | n/a | aisstream.io/documentation |
| 20-21 | COPERNICUS_CLIENT_ID / COPERNICUS_CLIENT_SECRET | 1 | Free account | Register, then: "you will be prompted to verify your email address by receiving a verification email… click on the 'Verify email address' link". Note: the CDSE docs get tokens with the account **username and password** (client_id=cdse-public). The collector looks for COPERNICUS_CLIENT_ID/SECRET or COPERNICUS_ACCESS_TOKEN, so the collector's credential names may not match. | Account credentials / token | Not checked | Yes, verification link by email | documentation.dataspace.copernicus.eu/Registration.html; documentation.dataspace.copernicus.eu/APIs/Token.html |
| 22 | EARTHDATA_TOKEN | 1 | Free | Register, then "go to your email inbox… activate your account by clicking the activation link". Then Generate Token. Tokens last 60 days. | Secret token | Not checked | Yes, activation link by email | urs.earthdata.nasa.gov/documentation/for_users/how_to_register; …/user_token |
| 23 | EMBER_API_KEY | 1 | Free | Request a key with an email address. "Email verification is used to ensure that API keys are secure and can only be overwritten by the owner of the email address." | Secret key | Datasets are downloadable (the download page returned a Cloudflare challenge, so details are unverified). | Yes, email verification | ember-energy.org/data/api/ |
| 24 | GIE_AGSI_API_KEY | 1 | Free, self-service | Register with first name, last name, email, password, company. Telephone is optional. After login, "view your API key". | Secret key | Not checked | Email address entered. Confirmation not mentioned in the manual. | gie.eu GIE API manual v013 (Mar 2025) |
| 25 | GITHUB_TOKEN | 1 | Free | A GitHub account needs "a verified email address". "During sign up, you'll be asked to verify your email address." | Secret token | Yes. GitHub docs give search rate limits "For unauthenticated requests… up to 10 requests per minute". The collector uses /search/repositories. | Yes, email verification | docs.github.com creating-an-account; docs.github.com REST search rate limit |
| 26 | GOOGLE_FACTCHECK_API_KEY | 1 | Free (API key) | "To use this API, you must set up an API key." Keys are created in a Google Cloud project, which needs a Google account. | Secret key | Not checked | A Google account is needed. Its verification steps were not checked. | developers.google.com/fact-check/tools/api; docs.cloud.google.com/docs/authentication/api-keys |
| 27 | MAXMIND_LICENSE_KEY | 1 | Free (GeoLite) | Create a MaxMind account. "we'll send you an email with login information". The password page says "Once your account request is approved, you'll receive an email… a one-time-use link to set your password." Then generate a license key. | Secret key | Not checked | Yes, login/password link by email | dev.maxmind.com/geoip/geolite2-free-geolocation-data; support.maxmind.com create-a-maxmind-account; set-your-maxmind-password |
| 28 | SAM_GOV_API_KEY | 1 | Free | "Registered user can request for a public API" on the Account Details page of SAM.gov. SAM.gov accounts sign in through **Login.gov**: "Your username and password are managed by Login.gov." The Opportunities page says you enter your account password to view the key. The Entity API page says a one-time password "will be sent to your email address". A non-federal individual not linked to an entity gets 10 requests/day. | Secret key | SAM.gov says public data can be searched and downloaded on the site. A daily bulk CSV is reported by third parties (official data-services page rendered empty, so **unverified**). | Login.gov account (email-based). A one-time password by email may be needed to view the key. | open.gsa.gov/api/get-opportunities-public-api/; sam.gov/content/entity-registration; open.gsa.gov/api/entity-api/ |
| 29 | TELEGRAM_BOT_TOKEN | 1 | Free | Create a bot by contacting @BotFather in Telegram with /newbot. This needs a **Telegram account**, which is tied to a phone number rather than an email inbox. | Secret token | No | No email. Telegram account/phone needed. | core.telegram.org/bots/api; core.telegram.org/bots/tutorial |
| 30 | TRADE_GOV_API_KEY | 1 | Free, self-service | Create a portal account. The FAQ says: click "Send Verification Code", then "Check your email and input the verification code". Then subscribe and find the key under Profile. | Secret subscription key | Not checked | Yes, verification code by email | developer.trade.gov; developer.trade.gov/new-account-faqs |
| 31 | UCDP_ACCESS_TOKEN | 1 | Free, **but by application** | "authenticated access via token was introduced." "contact the API maintainer to request an access token" by email, giving name, affiliation, role and intended use. "All requests are reviewed and responded to within 3–5 working days." | Secret token | Yes. The UCDP Dataset Download Center offers free CSV downloads of all datasets, including GED. | Yes, request and reply by email | ucdp.uu.se/apidocs/; ucdp.uu.se/downloads/ |
| 32 | USDA_FAS_API_KEY | 1 | Free, self-service | "users need an API key which can be obtained from API.Data.Gov". The api.data.gov signup widget asks for first name, last name, email and use description. Its settings are `sendWelcomeEmail: true` and `verifyEmail: false`, and the key is shown on the page. | Secret key | Not checked | Email address entered. A welcome email is sent, but no verification is required. | apps.fas.usda.gov/opendatawebv2 (via search snippet); api.data.gov signup widget script |
| 33 | USPTO_API_KEY | 1 | Free, but **identity verification required** | Since 18 Jun 2026 ODP needs a USPTO.gov account with MFA (authenticator app). "API access requires that you have a USPTO.gov account that is ID.me verified." Also: the PatentsView API is being migrated, and "Previously-issued API keys for the PatentSearch API will not be compatible with ODP APIs." The collector still calls the legacy `search.patentsview.org/api/v1/patent/`. | Secret key | PatentsView bulk datasets are on ODP, but ODP website use also requires a USPTO.gov account. | Email address needed for the account. ID.me identity check. | data.uspto.gov/apis/getting-started; data.uspto.gov/support/universal-registration; data.uspto.gov/support/transition-guide/patentsview |

## Summary

### Can the keys be obtained?


The 62 waiting operations belong to 29 providers (31 variables). ReliefWeb is a 30th provider in the table, but none of its operations are waiting.

**Free and self-service, obtainable by Andrew with an email address: 24 providers, 53 of the 62 waiting operations.**
- Plain email or account signup (22 providers, 51 ops): FRED, CoinGecko (Demo), EIA, Finnhub, Alpha Vantage, UN Comtrade, WTO, Cloudflare, HDX (no signup at all, just a self-made identifier), IOM DTM, NASA FIRMS, OpenAQ, Windy (free tier), Copernicus, Earthdata, Ember, GIE, GitHub, Google Fact Check, MaxMind, Trade.gov, USDA FAS.
- SAM.gov (1 op): free and self-service, but it needs a SAM.gov account that signs in through Login.gov.
- Telegram (1 op): free, but it needs a Telegram account (phone-based) to create a bot with @BotFather.

**Not freely obtainable, or obtainable only with approval (5 providers, 9 operations):**
- Amadeus self-service (AMADEUS_CLIENT_ID/SECRET): deprecated, no longer issued. 4 ops.
- Reddit (REDDIT_CLIENT_ID/SECRET): explicit approval required, and public API access ends March 2027. 2 ops.
- UCDP (UCDP_ACCESS_TOKEN): token by email application, reviewed in 3–5 working days. 1 op. The free download-center CSVs are an alternative.
- USPTO (USPTO_API_KEY): needs an ID.me identity-verified USPTO.gov account with MFA. 1 op. The collector also targets the legacy PatentsView endpoint.
- AISStream (AISSTREAM_API_KEY): key creation disabled, service shuts down 31 Dec 2026. 1 op.
- ReliefWeb (RELIEFWEB_APPNAME): pre-approved appname, and only organizational email addresses are accepted. 0 ops waiting, since both already fetched.

**Paid:** none of the waiting sources requires payment for the key itself. CoinGecko, Alpha Vantage, Finnhub, Windy and Comtrade sell higher-limit tiers.

### Keyless routes the official docs show

- CoinGecko Keyless Public API
- EIA bulk download facility
- GitHub unauthenticated search
- UCDP download center CSVs
- HDX needs only a self-made identifier

### Is an email inbox needed?

**Yes, for most providers, but not for all.** There are three levels:

1. **An email address must be entered, with no confirmation step documented:** FRED (activated immediately), Alpha Vantage, GIE, Finnhub, OpenAQ, WTO, DTM, Windy. For Finnhub, OpenAQ, WTO, DTM and Windy it is unverified whether a confirmation email is sent. HDX only encodes the email into the identifier.
2. **A confirmation email, link or code must be opened or entered:**
   - CoinGecko (confirmation email)
   - UN Comtrade (verification code)
   - Trade.gov (verification code)
   - Cloudflare (verification email)
   - Copernicus (verification link)
   - Earthdata (activation link)
   - Ember (email verification)
   - GitHub (verify email)
   - MaxMind (login info and password link by email)
   - SAM.gov/Login.gov (email-based account; a one-time password by email may be needed to view the key)
3. **The key or approval itself arrives by email:**
   - EIA (key sent to email)
   - NASA FIRMS (key sent to email)
   - USDA/api.data.gov (welcome email, but the key is also shown on the page)
   - ReliefWeb (approval reply by email)
   - UCDP (token by email reply)

Telegram is the exception: it needs a Telegram account, not an email inbox.

Also note: Andrew would have to do these signups himself or approve them. Several involve identity or account checks (Login.gov, ID.me, Google account). The standing rule is not to add or use keys unless Andrew asks.

## Unverified or incomplete

- Email confirmation for Finnhub, OpenAQ, WTO, DTM and Windy.
- Alpha Vantage key delivery method.
- FIRMS keyless CSV files (the pages need JavaScript).
- SAM.gov daily bulk CSV (official page rendered empty).
- Whether Reddit stopped accepting new API requests on 31 Oct 2026 (third-party source only).
- The Amadeus decommission date of 17 Jul 2026 comes from trade press. The official evidence found is the GitHub deprecation notice and the /self-service redirect.
- Google account verification steps for the Fact Check key.
- Ember download details (Cloudflare challenge).
- The FRED page could not be fetched with curl (TLS drop) but was read with WebFetch.
