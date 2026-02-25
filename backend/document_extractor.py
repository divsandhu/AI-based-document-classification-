import cv2
import numpy as np
from paddleocr import PPStructure
from typing import Any, Dict, List


class DocumentExtractor:
    """
    Thin wrapper around PaddleOCR's PPStructure layout engine.

    This module is adapted from the Colab notebook implementation, but:
    - Removes all Google Drive / os.walk dataset code.
    - Exposes a clean, reusable class that works with in‑memory images.
    """

    def __init__(self, lang: str = "en", use_gpu: bool = False) -> None:
        # In production we usually keep logging quiet and choose device explicitly.
        print(f"Loading PaddleOCR PPStructure (lang={lang}, use_gpu={use_gpu})...")
        self.engine = PPStructure(lang=lang, show_log=False, use_gpu=use_gpu)

    def process_numpy_image(self, image_bgr: np.ndarray) -> List[Dict[str, Any]]:
        """
        Run layout + OCR on a single-page document image (OpenCV BGR array).

        Returns a flat list of layout elements, each containing:
        - layout_token: high level region type (text, title, table, figure, etc.)
        - bbox: {x, y, w, h} in pixel coordinates
        - text: OCR text content for the region
        """
        if image_bgr is None or image_bgr.size == 0:
            raise ValueError("Empty image passed to DocumentExtractor.")

        results = self.engine(image_bgr)
        elements: List[Dict[str, Any]] = []

        for res in results:
            layout_token = res.get("type", "unknown")
            bbox = res.get("bbox", [0, 0, 0, 0])
            x, y = bbox[0], bbox[1]
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]

            raw_text = ""
            region_result = res.get("res")
            if region_result:
                # Tables come back with an HTML representation
                if layout_token == "table":
                    raw_text = region_result.get("html", "")
                # Most other regions are lists of line dicts: {"text": "...", ...}
                elif isinstance(region_result, list):
                    text_lines = [
                        line.get("text", "")
                        for line in region_result
                        if isinstance(line, dict) and "text" in line
                    ]
                    raw_text = "\n".join(text_lines)

            elements.append(
                {
                    "layout_token": layout_token,
                    "bbox": {"x": int(x), "y": int(y), "w": int(w), "h": int(h)},
                    "text": raw_text,
                }
            )

        return elements

