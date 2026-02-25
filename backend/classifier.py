from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

import numpy as np

from .multimodal_embedder import MultimodalEmbedder


@dataclass
class PredictionResult:
    category: str
    confidence: float


class SimpleCLIPClassifier:
    """
    Lightweight cosine-similarity classifier over CLIP embeddings.

    Instead of training a full supervised model, we:
    - Embed a few descriptive prompts per document type using CLIP's text encoder.
    - Average those embeddings into a prototype per category.
    - For an incoming document vector, pick the prototype with highest cosine similarity.
    """

    def __init__(self, embedder: MultimodalEmbedder) -> None:
        self.embedder = embedder

        # You can expand/tune these prompts as you gather real data.
        self.category_prompts: Dict[str, List[str]] = {
            "invoice": [
                "a scanned invoice document with line items and totals",
                "a commercial invoice with billing and shipping information",
            ],
            "contract": [
                "a legal contract document with clauses and signatures",
                "a business agreement contract between two parties",
            ],
            "report": [
                "a formal report with headings, sections, and charts",
                "a business report summarizing performance metrics",
            ],
            "email": [
                "a printed email message with sender and recipient",
                "an email conversation with subject and body text",
            ],
            "other": [
                "a generic office document that does not fit into invoice, contract, report, or email",
            ],
        }

        self.labels: List[str] = list(self.category_prompts.keys())
        self.prototype_matrix: np.ndarray = self._build_prototype_matrix()

    def _build_prototype_matrix(self) -> np.ndarray:
        """
        Encode label prompts and average per category.
        Returns an array of shape [num_categories, D].
        """
        prototypes: List[np.ndarray] = []

        for label in self.labels:
            prompts = self.category_prompts[label]
            text_vectors = self.embedder.encode_label_texts(prompts)  # [K, D]
            proto = text_vectors.mean(axis=0)
            # Normalize again after averaging to stay in cosine space.
            norm = np.linalg.norm(proto) + 1e-12
            proto = proto / norm
            prototypes.append(proto)

        return np.stack(prototypes, axis=0)

    def predict(self, doc_vector: np.ndarray) -> PredictionResult:
        """
        Predict the closest category for a given document embedding.
        """
        if doc_vector.ndim != 1:
            raise ValueError("Expected a 1D document vector.")

        # Ensure the vector is normalized to unit length.
        norm = np.linalg.norm(doc_vector) + 1e-12
        doc_vec = doc_vector / norm

        # Cosine similarity in normalized space is just dot product.
        sims = self.prototype_matrix @ doc_vec  # [num_categories]
        best_idx = int(np.argmax(sims))
        best_label = self.labels[best_idx]
        best_score = float(sims[best_idx])

        return PredictionResult(category=best_label, confidence=best_score)

