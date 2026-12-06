# Homework Helper

A student-friendly study assistant built with FastAPI, vanilla JavaScript and Google's Gemini API.

## Features

- Four guided study modes using Gemini: step-by-step explanations, hints, practice quizzes and flashcards.
- Browser-side OCR for uploaded homework images (Tesseract.js).
- Optional one-frame screen capture followed by OCR. The selected screen image is processed in the browser; it is not continuously streamed to the AI.
- Responsive layout for desktop, tablets and phones.
- Installable Progressive Web App (PWA) shell with basic offline asset caching.
- Capacitor configuration and preparation script for native iOS and Android projects.
- API health endpoint at `/api/health`.

## Run locally

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set a valid `GEMINI_API_KEY`.
5. Start the server: `uvicorn app:app --reload`.
6. Open `http://127.0.0.1:8000`.

## Run tests

```sh
pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions runs tests on Python 3.10, 3.11 and 3.12.

## Web deployment

A Render Blueprint is included in `render.yaml`. Create a new Blueprint from this repository in Render and set the private `GEMINI_API_KEY` environment variable in the service dashboard. Never put the API key in source code, frontend JavaScript, or a public repository. The Dockerfile is also available for container-based hosting.

The app needs a persistent HTTPS deployment for screen capture and public use. Native Capacitor requests are allowed from `capacitor://localhost` and `https://localhost`; set `CORS_ORIGINS` to a comma-separated list if you add a separate trusted web frontend. Do not use a wildcard origin for a production app. Gemini API usage is billed/limited according to the Google project attached to the configured key. Before public launch, configure usage quotas, monitor costs, and add production-grade abuse protection and operational monitoring.

## Mobile app preparation

The project includes Capacitor configuration. With Node.js 20 or newer installed:

```sh
npm install
npm run mobile:prepare
npx cap add android
npx cap add ios
npx cap sync
```

Open Android Studio to build/sign Android. iOS builds and signing require macOS with Xcode. The `Native mobile builds` GitHub Actions workflow can also be run manually or triggered by a `v*` tag; it produces an unsigned Android debug APK and an iOS Simulator build as downloadable workflow artifacts. These are test builds, not store-ready signed releases. Set `HOMEWORK_HELPER_API_BASE` in `static/native-config.js` to the HTTPS URL of the deployed backend before building native apps. Do not include secrets in that file.

**Store publication is not automated by this repository.** Apple and Google require developer accounts, identity and legal declarations, app signing, store listing assets, privacy disclosures, review, and any required account-owner actions. A thin website wrapper may be rejected unless the submitted app provides sufficient native-app value and complies with each store's current review rules.

## Privacy and limitations

- A student's typed question is sent to the configured backend and then to Google's Gemini API to generate an answer.
- OCR runs in the user's browser; the extracted text is placed in the question box and is sent to the backend only when the user submits it.
- Screen capture is user-initiated and permission-based; only a single captured frame is OCR-processed.
- No user accounts or saved chat history are currently implemented.
- AI answers can be wrong and must be checked with a teacher or trusted source.
- OCR quality varies; handwriting, diagrams and low-quality images may not be recognised.
- Offline caching stores the app shell only. AI answers require an internet connection.
- Review `static/privacy.html` and obtain appropriate legal/privacy advice before public release, particularly because the app is intended for students and may be used by children.


## Project wiki, security and user guide

- Repository documentation wiki pages: [`docs/wiki/Home.md`](docs/wiki/Home.md) (the separate GitHub Wiki still needs its first page to be published).
- Security vulnerability reporting policy: [`SECURITY.md`](SECURITY.md), shown by GitHub in the Security area when recognised.

- First-use safety agreement: shown before the study interface is available; acceptance is versioned in the browser on that device.
- Safety & Acceptable Use Policy: [`static/safety.html`](static/safety.html) (served at `/safety`).
- Student and parent/carer user guide: [`static/guide.html`](static/guide.html) (served at `/guide`).
- Risk register and launch checklist: [`docs/safety-risk-register.md`](docs/safety-risk-register.md).
- Privacy notice: [`static/privacy.html`](static/privacy.html) (served at `/privacy`).

**Important:** These are launch-draft documents, not a legal compliance certification. The operator must complete the owner/contact, hosting, retention, incident response and child-privacy reviews before inviting children or the public to use the service. The agreement screen records a local acknowledgement only; it does not verify age, identity, parental authority or legally valid parental consent.
