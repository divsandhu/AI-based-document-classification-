import io
from typing import Any, Dict, List

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

from .classifier import SimpleCLIPClassifier
from .document_extractor import DocumentExtractor
from .multimodal_embedder import MultimodalEmbedder


app = FastAPI(
    title="AI Document Classification API",
    description=(
        "OCR + layout extraction (PaddleOCR) + CLIP-based multimodal embeddings "
        "for document type classification."
    ),
    version="0.1.0",
)

# Allow the React/Vite frontend (default ports 3000/5173) to call this API in dev.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


document_extractor: DocumentExtractor | None = None
multimodal_embedder: MultimodalEmbedder | None = None
classifier: SimpleCLIPClassifier | None = None


@app.on_event("startup")
def load_models() -> None:
    """
    Load heavy ML models once at server startup.
    This keeps per-request latency low and avoids repeated GPU/CPU initialization.
    """
    global document_extractor, multimodal_embedder, classifier

    document_extractor = DocumentExtractor(lang="en", use_gpu=False)
    multimodal_embedder = MultimodalEmbedder(model_name="openai/clip-vit-base-patch32")
    classifier = SimpleCLIPClassifier(embedder=multimodal_embedder)


@app.get("/health")
def health_check() -> Dict[str, Any]:
    return {"status": "ok"}


def _ensure_models_loaded() -> None:
    if document_extractor is None or multimodal_embedder is None or classifier is None:
        raise HTTPException(status_code=500, detail="Models not loaded yet.")


def _read_upload_to_pil(upload: UploadFile) -> Image.Image:
    """
    Convert an uploaded file to a PIL image in RGB mode.
    """
    content = upload.file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")

    try:
        image = Image.open(io.BytesIO(content)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid image.")

    return image


def _pil_to_bgr(image: Image.Image) -> np.ndarray:
    """
    Convert a PIL RGB image to an OpenCV-style BGR numpy array.
    PPStructure expects images in BGR order.
    """
    rgb = np.array(image)
    if rgb.ndim != 3 or rgb.shape[2] != 3:
        raise HTTPException(status_code=400, detail="Unsupported image shape.")

    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    return bgr


@app.post("/predict")
async def predict(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Main inference endpoint.

    Request:
      - multipart/form-data with a single image file field named `file`.

    Response:
      {
        "category": string,
        "confidence": float,
        "elements": [
          {
            "layout_token": string,
            "bbox": { "x": int, "y": int, "w": int, "h": int },
            "text": string
          }
        ]
      }
    """
    _ensure_models_loaded()
    assert document_extractor is not None
    assert multimodal_embedder is not None
    assert classifier is not None

    image = _read_upload_to_pil(file)
    image_bgr = _pil_to_bgr(image)

    # 1) OCR + layout extraction with PaddleOCR PPStructure
    try:
        elements = document_extractor.process_numpy_image(image_bgr)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR/layout extraction failed: {e}")

    # 2) Consolidate text for the multimodal CLIP fingerprint
    combined_text_parts: List[str] = []
    for el in elements:
        text = el.get("text")
        if text:
            combined_text_parts.append(text)
    combined_text = " ".join(combined_text_parts)

    # 3) Multimodal embedding with CLIP (image + text)
    try:
        doc_vector = multimodal_embedder.generate_fingerprint_from_pil(
            image=image, ocr_text=combined_text
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Multimodal embedding failed: {e}")

    # 4) Simple cosine-similarity classifier over CLIP prototypes
    prediction = classifier.predict(doc_vector)

    response = {
        "category": prediction.category,
        "confidence": prediction.confidence,
        "elements": elements,
    }
    return response


if __name__ == "__main__":
    # Handy for local debugging: `python backend/app.py`
    import uvicorn

    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)

