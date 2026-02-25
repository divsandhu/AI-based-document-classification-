# Frontend - AI Document Classifier UI

This is a minimal but professional React + Vite frontend for your
document classification system.

## Features

- **Drag & drop upload** (with click-to-browse fallback).
- **Document preview** with the original image.
- **Bounding box overlay** for layout regions returned by the backend.
- **Predicted category + confidence** display.
- **Scrollable text view** of extracted OCR content per layout region.

## Project structure

- `src/App.jsx` – Entry point that renders the `Home` page.
- `src/pages/Home.jsx` – Main page layout and application logic.
- `src/components/Dropzone.jsx` – Drag & drop file upload component.
- `src/components/BoundingBoxOverlay.jsx` – Image preview + bounding boxes.
- `src/components/ResultPanel.jsx` – Category/confidence + extracted text.
- `src/services/api.js` – Axios wrapper for calling the FastAPI backend.
- `src/styles.css` – Global styles and layout.

## Backend integration

The frontend expects the FastAPI backend to be running locally on:

- `http://localhost:8000`

and exposes:

- `POST /predict` – as implemented in the backend.

The base URL is configured in:

- `src/services/api.js`:

```js
const API_BASE_URL = "http://localhost:8000";
```

Adjust this value if you deploy the backend elsewhere.

## Getting started

1. **Install dependencies**

```bash
cd frontend
npm install
```

2. **Run the dev server**

```bash
npm run dev
```

Vite will print the local URL, typically:

- `http://localhost:5173`

3. **Ensure the backend is running**

- From the `backend` folder:

```bash
uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
```

4. **Use the UI**

- Open the Vite URL in your browser.
- Drag & drop a document image or click the upload area.
- The UI will:
  - call `/predict` with the uploaded file,
  - preview the image with layout bounding boxes,
  - show the predicted category and confidence,
  - list extracted text per region.

This gives you a clean, interview-ready full-stack demo of your
AI-based document classification system.

