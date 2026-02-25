import { useCallback, useRef, useState } from "react";

function Dropzone({ onFileSelected, disabled }) {
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef(null);

  const handleFiles = useCallback(
    (files) => {
      if (!files || files.length === 0) return;
      const file = files[0];
      onFileSelected?.(file);
    },
    [onFileSelected]
  );

  const onDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
    if (disabled) return;
    handleFiles(event.dataTransfer.files);
  };

  const onDragOver = (event) => {
    event.preventDefault();
    event.stopPropagation();
    if (disabled) return;
    setIsDragging(true);
  };

  const onDragLeave = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
  };

  const onClick = () => {
    if (disabled) return;
    inputRef.current?.click();
  };

  const onChange = (event) => {
    if (disabled) return;
    handleFiles(event.target.files);
  };

  return (
    <div className="dropzone-wrapper">
      <div
        className={`dropzone ${isDragging ? "dropzone--active" : ""} ${
          disabled ? "dropzone--disabled" : ""
        }`}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onClick={onClick}
      >
        <p className="dropzone-title">Upload a document image</p>
        <p className="dropzone-subtitle">
          Drag &amp; drop a file here, or click to browse
        </p>
        <p className="dropzone-hint">Supported formats: JPG, PNG, TIFF</p>
      </div>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        style={{ display: "none" }}
        onChange={onChange}
      />
    </div>
  );
}

export default Dropzone;

