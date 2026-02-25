import { useState } from "react";
import Dropzone from "../components/Dropzone.jsx";
import BoundingBoxOverlay from "../components/BoundingBoxOverlay.jsx";
import ResultPanel from "../components/ResultPanel.jsx";
import { uploadDocument } from "../services/api.js";

function Home() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFileSelected = async (file) => {
    setSelectedFile(file);
    setResult(null);
    setError("");

    try {
      setIsLoading(true);
      const data = await uploadDocument(file);
      setResult(data);
    } catch (err) {
      console.error(err);
      const message =
        err?.response?.data?.detail ||
        err?.message ||
        "Failed to classify document.";
      setError(message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="page">
      <header className="header">
        <div>
          <h1 className="app-title">AI Document Classifier</h1>
          <p className="app-subtitle">
            Upload a document image to run OCR, layout extraction, and
            multimodal classification.
          </p>
        </div>
      </header>

      <main className="main">
        <section className="top-row">
          <Dropzone onFileSelected={handleFileSelected} disabled={isLoading} />
        </section>

        <section className="content-row">
          <BoundingBoxOverlay
            imageFile={selectedFile}
            elements={result?.elements || []}
          />
          <ResultPanel result={result} isLoading={isLoading} error={error} />
        </section>
      </main>

      <footer className="footer">
        <p>
          Backend: FastAPI + PaddleOCR + CLIP &nbsp;•&nbsp; Frontend: React +
          Vite
        </p>
      </footer>
    </div>
  );
}

export default Home;

