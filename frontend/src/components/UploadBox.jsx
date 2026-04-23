import { useCallback, useState } from "react";
import { FiUploadCloud, FiX } from "react-icons/fi";

function UploadBox({ onFileSelect, disabled }) {
  const [dragActive, setDragActive] = useState(false);
  const [preview, setPreview] = useState(null);
  const [fileName, setFileName] = useState("");

  const handleFile = useCallback(
    (file) => {
      if (!file) return;
      const validTypes = ["image/png", "image/jpeg", "image/jpg"];
      if (!validTypes.includes(file.type)) {
        alert("Please upload a PNG or JPEG image.");
        return;
      }
      setFileName(file.name);
      setPreview(URL.createObjectURL(file));
      onFileSelect(file);
    },
    [onFileSelect]
  );

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") setDragActive(true);
    else if (e.type === "dragleave") setDragActive(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files?.[0]) handleFile(e.dataTransfer.files[0]);
  };

  const handleChange = (e) => {
    if (e.target.files?.[0]) handleFile(e.target.files[0]);
  };

  const clearFile = () => {
    setPreview(null);
    setFileName("");
    onFileSelect(null);
  };

  return (
    <div
      className={`upload-box ${dragActive ? "drag-active" : ""} ${preview ? "has-preview" : ""}`}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
    >
      {preview ? (
        <div className="upload-preview">
          <img src={preview} alt="Preview" />
          <div className="preview-overlay">
            <span className="preview-name">{fileName}</span>
            <button className="btn-icon btn-clear" onClick={clearFile} disabled={disabled}>
              <FiX />
            </button>
          </div>
        </div>
      ) : (
        <label className="upload-label">
          <FiUploadCloud className="upload-icon" />
          <span className="upload-text">Drag & drop your chest X-ray here</span>
          <span className="upload-subtext">or click to browse (PNG, JPG)</span>
          <input
            type="file"
            accept="image/png,image/jpeg,image/jpg"
            onChange={handleChange}
            hidden
            disabled={disabled}
          />
        </label>
      )}
    </div>
  );
}

export default UploadBox;
