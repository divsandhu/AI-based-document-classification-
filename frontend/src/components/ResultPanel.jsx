function ResultPanel({ result, isLoading, error }) {
  if (isLoading) {
    return (
      <div className="result-panel">
        <p className="status-text">Running OCR and classification...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="result-panel">
        <p className="status-text status-text--error">{error}</p>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="result-panel">
        <p className="status-text">
          Classification results will appear here after you upload a document.
        </p>
      </div>
    );
  }

  const { category, confidence, elements } = result;
  const sortedElements = (elements || []).slice().sort((a, b) => {
    const ay = a?.bbox?.y ?? 0;
    const by = b?.bbox?.y ?? 0;
    return ay - by;
  });

  return (
    <div className="result-panel">
      <div className="result-header">
        <div>
          <p className="label">Predicted category</p>
          <p className="value value--category">
            {category ? category.toUpperCase() : "Unknown"}
          </p>
        </div>
        <div>
          <p className="label">Confidence</p>
          <p className="value">
            {confidence !== undefined
              ? `${(confidence * 100).toFixed(1)}%`
              : "N/A"}
          </p>
        </div>
      </div>

      <div className="result-body">
        <p className="section-title">Extracted text by layout region</p>
        <div className="elements-list">
          {sortedElements.length === 0 && (
            <p className="placeholder-text">
              No text regions were detected in this document.
            </p>
          )}
          {sortedElements.map((el, idx) => (
            <div key={idx} className="element-card">
              <div className="element-meta">
                <span className="badge">
                  {el.layout_token ? el.layout_token.toUpperCase() : "UNKNOWN"}
                </span>
                {el.bbox && (
                  <span className="bbox-label">
                    x:{el.bbox.x}, y:{el.bbox.y}, w:{el.bbox.w}, h:{el.bbox.h}
                  </span>
                )}
              </div>
              <pre className="element-text">
                {el.text ? el.text : "No text extracted for this region."}
              </pre>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default ResultPanel;

