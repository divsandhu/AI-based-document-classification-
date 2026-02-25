import torch
import numpy as np
from typing import List, Sequence
from PIL import Image
from transformers import CLIPProcessor, CLIPModel


class MultimodalEmbedder:
    """
    CLIP-based document fingerprint generator.

    Adapted from the Colab `MultimodalEmbedder`:
    - Uses the same `openai/clip-vit-base-patch32` model.
    - Fuses image and OCR text into a single normalized vector.
    - Adds a helper for encoding category label texts for the classifier.
    """

    def __init__(self, model_name: str = "openai/clip-vit-base-patch32") -> None:
        print(f"Loading Dual-Encoder Model: {model_name}...")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = CLIPModel.from_pretrained(model_name).to(self.device)
        self.processor = CLIPProcessor.from_pretrained(model_name)
        print(f"✅ CLIP model loaded on {self.device.upper()}")

    def generate_fingerprint_from_pil(
        self, image: Image.Image, ocr_text: str | None
    ) -> np.ndarray:
        """
        Takes a PIL image and OCR text, runs them through CLIP, and
        returns a single L2-normalized fused embedding as a NumPy array.
        """
        if image.mode != "RGB":
            image = image.convert("RGB")

        truncated_text = ocr_text[:300] if ocr_text else "empty document"

        inputs = self.processor(
            text=[truncated_text],
            images=image,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=77,
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)

        image_embeds = outputs.image_embeds  # [1, D]
        text_embeds = outputs.text_embeds  # [1, D]

        fused = (image_embeds + text_embeds) / 2.0
        fused = fused / fused.norm(dim=-1, keepdim=True)

        return fused.squeeze(0).detach().cpu().numpy()

    def encode_label_texts(self, texts: Sequence[str]) -> np.ndarray:
        """
        Encode a list of label prompts using the CLIP text encoder.
        Returns an array of shape [N_labels, D], L2-normalized.
        """
        if not texts:
            raise ValueError("No texts provided to encode_label_texts.")

        inputs = self.processor(
            text=list(texts),
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=77,
        ).to(self.device)

        with torch.no_grad():
            # Using the official text feature helper for stability.
            text_features = self.model.get_text_features(**inputs)

        text_features = text_features / text_features.norm(dim=-1, keepdim=True)
        return text_features.detach().cpu().numpy()

