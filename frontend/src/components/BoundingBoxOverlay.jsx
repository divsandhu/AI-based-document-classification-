import { useEffect, useRef, useState } from "react";

function BoundingBoxOverlay({ imageFile, elements }) {
  const imgRef = useRef(null);
  const [dimensions, setDimensions] = useState({
    naturalWidth: 0,
    naturalHeight: 0,
    renderedWidth: 0,
    renderedHeight: 0,
  });

  useEffect(() => {
    // Reset dimensions when the image changes.
    setDimensions({
      naturalWidth: 0,
      naturalHeight: 0,
      renderedWidth: 0,
      renderedHeight: 0,
    });
  }, [imageFile]);

  const handleImageLoad = (event) => {
    const img = event.target;
    setDimensions({
      naturalWidth: img.naturalWidth,
      naturalHeight: img.naturalHeight,
      renderedWidth: img.clientWidth,
      renderedHeight: img.clientHeight,
    });
  };

  const { naturalWidth, naturalHeight, renderedWidth, renderedHeight } =
    dimensions;

  const scaleX = naturalWidth ? renderedWidth / naturalWidth : 1;
  const scaleY = naturalHeight ? renderedHeight / naturalHeight : 1;

  const url = imageFile ? URL.createObjectURL(imageFile) : null;

  return (
    <div className="preview-panel">
      {imageFile ? (
        <div className="preview-wrapper">
          <div className="preview-image-container">
            <img
              ref={imgRef}
              src={url}
              alt="Uploaded document"
              className="preview-image"
              onLoad={handleImageLoad}
            />
            {elements?.map((el, index) => {
              const bbox = el.bbox || {};
              const x = (bbox.x || 0) * scaleX;
              const y = (bbox.y || 0) * scaleY;
              const w = (bbox.w || 0) * scaleX;
              const h = (bbox.h || 0) * scaleY;

              return (
                <div
                  key={index}
                  className="bbox"
                  style={{
                    left: `${x}px`,
                    top: `${y}px`,
                    width: `${w}px`,
                    height: `${h}px`,
                  }}
                  title={el.layout_token || ""}
                />
              );
            })}
          </div>
        </div>
      ) : (
        <p className="placeholder-text">
          Upload a document to see the preview and layout.
        </p>
      )}
    </div>
  );
}

export default BoundingBoxOverlay;

