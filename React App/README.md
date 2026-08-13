## Fake News Detector - Chrome Extension (React + Vite + Manifest V3)

A minimal Chrome Extension with a React popup that sends text to your local API at `http://127.0.0.1:8000/` and displays the returned prediction (e.g., `Fake News`).

### Prerequisites
- Node.js 18+
- Your API running locally and allowing CORS from the extension: `http://127.0.0.1:8000/`
  - Endpoint: POST `/` (root)
  - Payload: `{ "text": "paper is coming" }`
  - Response: `{ "prediction": "Fake News" }`

### Install
```bash
npm install
```

### Build
```bash
npm run build
```
This outputs the extension to `dist/` and copies `src/manifest.json` and icons (if any) automatically.

### Load into Chrome
1. Open Chrome → go to `chrome://extensions`.
2. Enable "Developer mode" (top right).
3. Click "Load unpacked" and select the `dist/` folder.
4. Pin the extension (puzzle icon) to access the popup quickly.

### Usage
1. Make sure your API is running at `http://127.0.0.1:8000/` and has CORS enabled for the extension (e.g., wildcard `*` for dev or specific origin).
2. Open the extension popup.
3. Paste or type the news text.
4. Click "Check News" to see the prediction.

### Configuration
- API URL is defined in `src/popup/App.tsx` (`DEFAULT_API_URL`). Change it if your endpoint differs (e.g., `http://127.0.0.1:8000/predict`).
- Icons: Place PNGs in `src/assets/icons/` named `icon16.png`, `icon32.png`, `icon48.png`, `icon128.png`; they are auto-copied on build. Update `src/manifest.json` `icons` object accordingly.

### Dev Notes
- Extensions cannot use the usual Vite dev server inside Chrome popup. Use `npm run build` and reload the unpacked extension after changes.
- If requests fail with CORS errors, configure your backend to include the appropriate `Access-Control-Allow-Origin` header for chrome-extension:// origins or `*` during development.




