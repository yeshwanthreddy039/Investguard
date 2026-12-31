# InvestGuard

Check an investment offer before you pay. B.Tech CSE major project, 2026-27.

**Status: Phase 3 complete.** Every part is built and tested. The classifier is trained and evaluated by script, but it is switched off until it has real labelled messages (see below). Design: see the "InvestGuard Phase 2 system design" doc.

| Part | Folder | Status |
| --- | --- | --- |
| AI service (Python, FastAPI): extractor, rule engine (English, Hindi, Telugu), @valid UPI rule, lookalike domains, official-list matching, risk engine, explanations in 3 languages | `ai-service/` | Done |
| Network checks: RDAP domain age, Google Safe Browsing, SSRF-safe fetcher, screenshot OCR | `ai-service/` | Done; run when `run_network_checks` is true |
| Unknown caller: number origin, 1600 rule, CNAP name mismatch, known-person number check, call-script signs, NSE phone matches | `ai-service/app/phone.py`, `analyzer.py` | Done |
| Classifier (character and word n-grams, logistic regression), real public training data, benchmark against the rules | `ai-service/ml/` | Done; evaluated on 7,298 real English SMS. Adds at most 10 points, and only to English text |
| Node API (Express, TypeScript): sign-up and sign-in, analysis, saved history with automatic deletion, feedback, admin dashboard; serves the website | `api/` | Done |
| Website: 3D home page of the backend, two films, six checks, unknown caller, checker, account page | `web-demo/` | Done; works on its own (browser engine) or with the API (server checks and accounts) |
| Docker Compose: API, AI service, MongoDB | `docker-compose.yml` | Done |
| Rules 1.3: task and part-time job scams, advance fees, sideloaded trading apps, stock-tip groups, digital arrest, secrecy, pay-to-receive traps (en/hi/te) | `ai-service/app/rules.py` | Done; no hits on the 4,499 genuine messages in the real data set |
| UPI QR codes and payment links (`upi://pay`, PhonePe, Paytm, GPay, BHIM): payee, name, amount, note; receive-money and brand-name traps | `ai-service/app/upi.py`, `web-demo/src/live.js` | Done; QR read on the phone (BarcodeDetector, or the bundled jsQR), also from a shared picture |
| Live link check: domain age where the link lands, redirects, OpenPhish and Phishing.Database lists, optional URLhaus and Safe Browsing | `ai-service/app/feeds.py`, `website.py`, `web-demo/api/link.js` | Done; server mode in the AI service, hosted site as a Vercel Function |
| Threat details for experts: threat type, attack vector, tactics, defanged indicators to copy | `ai-service/app/threat.py`, `web-demo/src/live.js` | Done; same result in the browser and on the server |

**Tests:** 127 Python tests (AI service and classifier), 9 API tests, browser-engine golden tests (`node web-demo/test_engine.js`), the live link check with a fake network (`node web-demo/test_link.js`), a Python-versus-browser comparison on 32 cases, 6 of them with a SEBI list loaded (`python web-demo/parity_check.py`), and two browser tests in `web-demo/e2e/`.

## Run everything

```bash
cp .env.example .env          # set AI_SERVICE_KEY, JWT_SECRET and ADMIN_EMAILS
docker compose up --build
# open http://localhost:8080  (website)   ·   http://localhost:8080/app.html  (account, history, admin)
```

Without Docker: start the AI service (`cd ai-service && AI_SERVICE_KEY=dev uvicorn app.main:app --port 8001`), then the API (`cd api && npm install && AI_SERVICE_KEY=dev STATIC_DIR=../web-demo npm run dev`). Without `MONGO_URL` the API keeps accounts and history in memory.

## API

| Method and path | Who | What |
| --- | --- | --- |
| `GET /api/health` | anyone | API status and whether the AI service answers |
| `POST /api/auth/register`, `POST /api/auth/login` | anyone | returns a token (7 days); passwords stored as bcrypt hashes |
| `GET /api/me` | signed in | the current user |
| `POST /api/analyze` | anyone | checks a message, payee, website, app or call; saved to history when signed in (`"save": false` to skip). Unknown fields such as a PIN are dropped, and digits typed after OTP, PIN or CVV are hidden before saving |
| `GET/DELETE /api/history`, `GET/DELETE /api/history/:id` | signed in | your saved checks only |
| `POST /api/feedback` | anyone | "it was a scam / genuine / not sure" for a check |
| `GET /api/admin/stats`, `GET/PATCH /api/admin/feedback` | admins (`ADMIN_EMAILS`) | checks by risk level and day, feedback review |

## Phone app: "Share to InvestGuard"

The website installs as an app on Android (a progressive web app). After installing, a user long-presses a suspicious message in WhatsApp, Telegram or SMS, taps **Share** and picks **InvestGuard**; the check runs at once. Screenshots can be shared too: the API reads them with OCR (`POST /api/ocr`) and never stores the image. InvestGuard never reads messages on its own, only what the user shares.

* `web-demo/manifest.webmanifest`: app name, icons and the `share_target` (POST to `./share`, text and one image).
* `web-demo/sw.js`: service worker. It receives the share, keeps it in a cache only until the page picks it up, and opens the app offline.
* `web-demo/src/pwa.js`: install button, and picks up the shared text or screenshot and runs the check.

Requirements: the site must be served over HTTPS (or `localhost`), and the user must install it first ("Install app" button, or Chrome menu > Add to home screen). iPhones do not support share targets for web apps; there, users paste the message.

**To ship it as an APK** (optional), wrap the hosted site as a Trusted Web Activity with Google's Bubblewrap tool: `npm i -g @bubblewrap/cli`, then `bubblewrap init --manifest=https://<your-domain>/manifest.webmanifest` and `bubblewrap build`. Publish the generated `assetlinks.json` at `https://<your-domain>/.well-known/assetlinks.json` so Android trusts the app. The share target carries over into the APK.

## Host the website on Vercel (for testing)

The website runs on its own (rules engine in the browser), so it can be hosted as a static site:

1. On vercel.com: **Add New > Project**, import this GitHub repository.
2. Set **Root Directory** to `web-demo`, **Framework Preset** to **Other**, and leave the build command empty.
3. Deploy. `web-demo/vercel.json` sets the service-worker and manifest headers; `.vercelignore` skips the render scripts.

On a static host, message checks, the phone app and text sharing work fully. Accounts, saved history, domain-age and Safe Browsing checks and screenshot reading need the API and AI service (Docker), which a static host does not run.

To use your own subdomain, add it in the Vercel project under **Settings > Domains**, then add the **CNAME** record Vercel shows at your domain's DNS provider.

## Live link check, QR scanner and threat details (rules 1.3)

- **On the hosted site** the browser runs the check at once, then asks `/api/link?u=<link>` (the Vercel Function in `web-demo/api/link.js`) for live facts and updates the report: the domain age of the page the link lands on (RDAP), the redirect chain, HTTPS, warning signs on the page, and matches on the free OpenPhish and Phishing.Database lists. It returns only these facts, never the page, so it cannot be used as a proxy. It refuses private and reserved addresses on every redirect, and allows 20 checks a minute per visitor.
- **Optional keys** (Vercel: Project → Settings → Environment Variables; server: `.env`): `URLHAUS_AUTH_KEY` (free from auth.abuse.ch; abuse.ch has required one since 30 June 2025) and `SAFE_BROWSING_API_KEY`. Without them the report says "not configured" for those two.
- **In server mode** the AI service does the same in `app/feeds.py` and `app/website.py`, and keeps a copy of each list for six hours (a saved copy for up to 48 hours if a list is down). A list that cannot be loaded is reported as "could not check", never as clean.
- **QR codes** are read on the phone: Chrome on Android has a built-in reader (BarcodeDetector); other browsers load `vendor/jsqr.min.js` (jsQR 1.4.0, Apache-2.0) on first use. A shared picture is checked for a QR code before it is sent for text reading.
- **Threat details** (the "for experts" panel under each report): threat type, attack vector, social-engineering tactics, and indicators in defanged form (`hxxps://evil[.]example[.]com`) with a Copy button, ready to paste into a cybercrime.gov.in complaint.
- Test it offline: `FAKE_NET=1 node web-demo/e2e/vercel_like_server.js`, then `BASE=http://localhost:8090 python web-demo/e2e/threat_test.py`.

## Rules 1.4: KYC phishing, SEBI register, complaint pack

- **KYC and account-block phishing** ("your account will be blocked, update KYC", "share the OTP", "install AnyDesk", "electricity will be disconnected tonight") is now caught in messages, in English, Hindi and Telugu, and named "KYC / account-block phishing". Genuine bank alerts such as "never share your OTP" are not treated as requests. None of the new patterns fired on the 4,499 genuine messages in the real data set.
- **SEBI register.** A registration number quoted in a message (INA, INH, INZ, INP) is looked up in SEBI's lists. Not on the list adds 25 ("not on SEBI's register"); on the list but under another name than the adviser you entered adds 25 ("belongs to … not to …"). A number is only called missing when its list is loaded. The browser loads `sebi.json` only when a check needs it.
- **Load SEBI's lists:** download Investment Adviser, Research Analyst, Registered Portfolio Managers and Registered Stock Brokers in equity segment from https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognised=yes, then from `ai-service/` run `python -m ml.import_sebi --as-of <date shown on SEBI's page> <files…>` and `python ../web-demo/build_config.py`. Only name, registration number and type are kept; e-mails, phone numbers and addresses are dropped.
- **Complaint pack:** a button on every report with warning signs builds a complaint for 1930 and cybercrime.gov.in from the check (what happened, amount, date, payee, transaction ID, the suspect's details and the warning signs) in English, Hindi or Telugu, with Copy and Share. Nothing is sent or saved, and it never asks for a PIN, OTP or password.

## Classifier and real data

```bash
cd ai-service
pip install -r requirements-ml.txt
python -m ml.fetch_data                          # downloads the two public datasets, writes data/ml/messages.csv
python -m ml.benchmark                           # link baseline vs rules vs classifier vs both: ml/reports/benchmark.md
python -m ml.train data/ml/messages.csv          # saves ml/model.joblib; the service loads it at start
```

**Data.** Two public, openly licensed SMS datasets, downloaded from GitHub:

* UCI SMS Spam Collection (Almeida, Gómez Hidalgo and Yamakami, ACM DocEng 2011; CC BY 4.0): 4,827 legitimate and 747 spam messages. The legitimate ones are mostly chats between students in Singapore.
* SMS phishing release of "On SMS Phishing Tactics and Infrastructure" (Nahapetyan et al., IEEE S&P 2024; MIT licence): about 68,000 phishing texts from public SMS gateways, confirmed as phishing by VirusTotal and APWG.

`ml/fetch_data.py` keeps English messages only, replaces links with `<URL>` and long numbers with `<NUM>` (no live scam links or phone numbers are kept), drops exact duplicates, and groups each campaign's template (a name or amount swapped) so at most 3 copies are kept and a template never sits in both training and test folds. Result: 7,298 messages (4,499 legitimate, 2,799 spam or phishing) in 7,146 template groups. The data file is not committed, because phishing texts can hold the real names of the people they were sent to; one command rebuilds it.

**Results** (5-fold, grouped by template; full tables in `ai-service/ml/reports/benchmark.md`):

| Method | Precision | Recall | F1 | False alarms on legitimate |
| --- | --- | --- | --- | --- |
| Link baseline (flags any message with a link) | 0.994 | 0.823 | 0.900 | 0.29% |
| Rules engine alone (caution band, 25+) | 0.0 | 0.0 | 0.0 | 0.02% (1 of 4,499) |
| Classifier alone (probability 0.5+) | 0.993 | 0.984 | 0.989 | 0.42% |
| Rules + classifier, as deployed | 0.0 | 0.0 | 0.0 | 0.02% (1 of 4,499) |

* On the UCI collection alone, the classic benchmark, the classifier scores precision 0.979, recall 0.943, F1 0.961, with 0.3% false alarms.
* Trained on UCI only (2011) and run on the NCSU phishing messages (2022–23), it catches 89.9%.
* The link baseline already gets F1 0.90, because almost no legitimate message in the public data has a link. So the data is easier than real life, and high scores here do not mean the same accuracy on an Indian phone.
* The rules engine catches almost none of this data (32 scam messages got 10 points for urgency; none reached 25). Its rules target Indian investment, UPI, OTP and "digital arrest" scams, while these datasets are mostly UK and US prize spam, parcel and bank phishing. That gap is why the classifier exists.

**Why the classifier adds only 10 points.** A weight of 25 (enough for the caution band on its own) would catch 96.5% of this data with 0.1% false alarms. But on 40 English examples we wrote for Indian bank and broker messages (made-up, so a warning sign rather than a measurement), the same model was confident that 5 of the 20 legitimate ones were scams, such as "Your new debit card has been dispatched" and "Dividend of Rs 4 per share has been credited". In the public data, legitimate messages are personal chats, so the model learned that formal, transactional wording looks like spam. Until it is tested on real Indian messages, it may only strengthen warning signs the rules found, never raise an alarm alone.

**Limits.** English only: the service skips the model for Hindi and Telugu script. No Indian transactional messages in the legitimate class. The Hindi Spam SMS and Dravidian Spam SMS datasets on IEEE DataPort (Ponnekanty and Sahoo; Elangovan and Abirami, 2023) need a sign-in, so they are not downloaded automatically: put them in the same `text,label,lang,source` format and run the same commands. `data/ml/demo_messages.csv` (60 made-up examples) only tests the pipeline: a model trained on it is marked `synthetic_only` and ignored by the service.

## Run the AI service now

```bash
cd ai-service
pip install -r requirements.txt
python -m pytest -q          # 68 tests
uvicorn app.main:app --port 8001
```

Try it:

```bash
curl -s localhost:8001/analyze -H 'content-type: application/json' \
  -d '{"text":"SEBI registered advisor! Guaranteed 5% daily returns. Send the amount to rajesh.k@okaxis","language":"te"}'
```

## Step 3 notes

- **Safe Browsing** needs a free API key in `SAFE_BROWSING_API_KEY` (non-commercial use only). Without it the report says "not configured" and the score is unaffected.
- **RDAP** finds the right registry through IANA's bootstrap file and caches it in `data/rdap_dns.json`. Some country domains have no RDAP service; the report then says the age is unknown.
- **OCR** uses Tesseract with English, Hindi and Telugu. The Docker image installs all three; on your own machine install the `tel` language pack too, or Telugu screenshots will read poorly (the response lists missing languages).
- **SSRF protection** is covered by tests for 127.0.0.1, 169.254.169.254, 10.x, IPv6 loopback, IPv4-mapped IPv6, localhost, non-http schemes, embedded credentials, redirects into private networks, redirect loops and oversized pages.

Check a call:

```bash
curl -s localhost:8001/analyze -H 'content-type: application/json' \
  -d '{"phone_number":"98765 43210","cnap_name":"Ramesh Kumar","claimed_identity":"bank","call_text":"Tell me the OTP to update your KYC"}'
```

## Unknown caller check: what it does and does not do

- **Does:** reads what the number itself shows: country code, a landline's STD city code, the 1600 series (TRAI Direction of 19 Nov 2025: banks from 1 Jan 2026, mutual funds from 15 Feb 2026, stockbrokers from 15 Mar 2026) and 1800 toll-free. It compares the name the user's phone showed (CNAP, on 4G/5G from 1 Nov 2026 under DoT's 13 Oct 2026 circular) with who the caller claims to be, matches numbers named in NSE investor cautions, and marks OTP requests, screen-sharing apps, "digital arrest" threats and account-block pressure in what the caller said (English, Hindi, Telugu).
- **Someone you know:** if the caller claims to be a friend or relative, the user can type the number they saved for that person. The two numbers are compared (last 10 digits); a different number adds 30 points with the advice to call back on the saved number. Nothing is looked up or stored.
- **Does not:** look up who owns a number, or where a caller is. No legitimate public source gives a private person's name or location from a phone number, and a tool that did could be used to track people. Indian mobile numbers carry no reliable city, because numbers stay with people when they move or change operator, so the report says that instead of guessing.

## The 3D scam film

`web-demo/media/scam-story-{en,hi,te}.mp4` (49 s, 1280×720, H.264 with AAC sound) are the same 3D film in English, Hindi and Telugu, each with its opening title, chapter names, subtitles and end card built in. The home page plays the version that matches the language buttons. The globe's land dots come from Natural Earth data (world-atlas, land-50m), and the soundtrack is synthesized by `film/sound.py`, with each sound timed to the animation.

To change and re-render it (needs three.js r128 and the npm packages below for fonts and map data):

```bash
cd web-demo/film
npm install three@0.128.0 @fontsource/noto-sans-telugu @fontsource/noto-sans-devanagari world-atlas@2 topojson-client@3
cp node_modules/three/build/three.min.js .            # vendor/ already holds the fonts, map data and topojson
FILM_LANG=te python keyframes.py 10.8 31 46.5          # look at a few frames first
for L in en hi te; do FILM_LANG=$L python render.py; done
python sound.py
for L in en hi te; do ffmpeg -i out/$L/scam-story.mp4 -i out/soundtrack.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart ../media/scam-story-$L.mp4; done
```

Each scene is filmed into its own MP4 and joined without re-encoding, so `FILM_LANG=en python render.py trap` re-films one scene. Names, numbers and apps shown in the film are made up.

## The explainer video

`web-demo/media/investguard-explained.mp4` (1 min 53 s, English, with music) walks through the real website: the problem, how a scam happens, the 3D backend, the six checks, the unknown-caller check, a live demo of the checker, what InvestGuard never does, and where to get help. `web-demo/explainer/make.py` films the actual page with a fake clock (smooth, frame-exact 3D), adds a pointer, captions and title cards (`cards.html`), and `sound.py` adds the music with a click on every pointer click:

```bash
cd web-demo/explainer
python make.py            # films every part, then joins them into out/explainer-silent.mp4
python sound.py 113.4 out/music.wav out/clicks_global.txt
ffmpeg -i out/explainer-silent.mp4 -i out/music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart ../media/investguard-explained.mp4
```

## Honesty rules built into the code

- SEBI Check and the NCRP suspect search are **guided** steps the user performs; results are stored as "user-checked", never "verified".
- The bundled RBI and NSE snapshots are **partial** and say so in every report. The SEBI registered list ships **empty**: load the official export through the admin dashboard.
- Missing information lowers confidence; it never adds risk points.
- Reports never use the word "fraud"; they list warning signs with sources.
