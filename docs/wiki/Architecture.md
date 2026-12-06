# Architecture

- **Frontend:** static HTML, CSS and JavaScript in `static/`.
- **Backend:** FastAPI application in `app.py`.
- **AI:** Gemini API called server-side. The API key belongs in a private server environment variable and must never be placed in browser code or committed to Git.
- **OCR:** Tesseract.js runs in the browser. The OCR library is loaded on demand.
- **PWA:** `static/manifest.webmanifest` and `static/sw.js` provide install metadata and app-shell caching.
- **Native preparation:** Capacitor configuration and GitHub Actions prepare Android debug and iOS Simulator builds.

## Request flow

1. The browser validates the study question and selected study mode.
2. The browser sends the question to the FastAPI `/api/ask` endpoint.
3. FastAPI validates the request and sends it to Gemini using a server-side key.
4. The backend returns the generated answer to the browser.

The app currently has no user accounts or saved chat-history feature. This does not prove that hosting logs, backups or AI-provider systems retain no information; see the [Privacy Policy](../../static/privacy.html).
