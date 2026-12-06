# Homework Helper

A student-friendly study assistant built with FastAPI, vanilla JavaScript and Google's Gemini API.

## Features

- Step-by-step homework explanations using Gemini.
- Browser-side OCR for uploaded homework images (Tesseract.js).
- Optional one-frame screen capture followed by OCR. The selected screen image is processed in the browser; it is not continuously streamed to the AI.
- Responsive layout for desktop, tablets and phones.
- API health endpoint at `/api/health`.

## Run locally

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set a valid `GEMINI_API_KEY`.
5. Start the server: `uvicorn app:app --reload`.
6. Open `http://127.0.0.1:8000`.

## Run tests

Install the development dependencies and run the automated backend tests:

```sh
pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions runs the test suite on Python 3.10, 3.11 and 3.12 for pushes to `main` or `codex/*` branches and for pull requests targeting `main`.

Never commit your real `.env` file or expose your Gemini API key in browser JavaScript.

## Deployment

Deploy the FastAPI application on a host that supports Python. Configure `GEMINI_API_KEY` as a private environment variable in the hosting provider and set the start command to:

```sh
uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}
```

Screen capture requires a secure context (HTTPS) in production and explicit permission from the user. OCR uses the Tesseract.js CDN, so image recognition requires internet access.

## Important limitations

- AI answers can be incorrect; students should check important work with a teacher.
- The app does not currently have accounts, saved chat history, billing, moderation dashboards, or app-store packaging.
- The Gemini API key and a suitable Google AI Studio project/quota are required for live AI answers.
- OCR extracts text from an image; it does not understand diagrams or handwriting reliably.
