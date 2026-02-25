# Backend - AI Document Classification API

This backend provides a production-style FastAPI server that exposes your
document classification pipeline as a simple HTTP API.

It is adapted from the Colab notebook:

- **OCR + layout extraction** using PaddleOCR `PPStructure`.
- **Multimodal embedding** using CLIP (`openai/clip-vit-base-patch32`) through
  `transformers` (`CLIPModel` + `CLIPProcessor`).
- **Lightweight classifier** using cosine similarity between document embeddings
  and CLIP-encoded label prompts (invoice, contract, report, email, other).

## Project structure

- `app.py` – FastAPI application and `/predict` endpoint.
- `document_extractor.py` – PaddleOCR PPStructure wrapper (OCR + layout).
- `multimodal_embedder.py` – CLIP-based multimodal embedding logic.
- `classifier.py` – Simple cosine-similarity classifier over CLIP prototypes.
- `requirements.txt` – Python dependencies for the backend.

## API contract

### `POST /predict`

**Request (multipart/form-data)**:

- `file`: image file (`.jpg`, `.jpeg`, `.png`, `.tif`, `.tiff`, etc.)

**Response (JSON)**:

```json
{
  "category": "invoice",
  "confidence": 0.92,
  "elements": [
    {
      "layout_token": "text",
      "bbox": { "x": 10, "y": 20, "w": 200, "h": 40 },
      "text": "Lorem ipsum..."
    }
  ]
}
```

## How it works

1. **Startup**
   - `app.py` loads:
     - a single global `DocumentExtractor` (PaddleOCR PPStructure),
     - a single global `MultimodalEmbedder` (CLIP),
     - a single global `SimpleCLIPClassifier` (cosine similarity over label prompts).
   - Models are created **once** at server startup, not per request.

2. **Inference (`/predict`)**
   - The uploaded image is read into memory and converted to:
     - a **PIL RGB image** (for CLIP),
     - an **OpenCV BGR array** (for PaddleOCR).
   - `DocumentExtractor` runs PPStructure to get:
     - layout regions (text, table, figure, etc.),
     - bounding boxes in pixel coordinates,
     - OCR text per region.
   - All region texts are concatenated into a single string.
   - `MultimodalEmbedder` computes a fused CLIP embedding:
     - image embedding + text embedding → averaged,
     - L2-normalized vector (good for cosine similarity).
   - `SimpleCLIPClassifier` compares that vector against CLIP-encoded
     label prompts and returns:
     - the best-matching **category**,
     - a cosine similarity **confidence** score.

## Running locally

1. **Create and activate a virtual environment (recommended)**

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate  # On Windows (PowerShell)
# source .venv/bin/activate  # On macOS / Linux
```

2. **Install dependencies**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> Note: PaddleOCR and PaddlePaddle wheels can be platform-specific.
> If installation fails on your OS/Python version, consult the official
> PaddlePaddle/PaddleOCR installation docs and adjust the versions as needed.

3. **Run the FastAPI server**

```bash
uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:

- OpenAPI docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

You can now point the React/Vite frontend to `http://localhost:8000/predict`.

