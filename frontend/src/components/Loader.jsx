function Loader({ text = "Analyzing X-Ray..." }) {
  return (
    <div className="loader-container">
      <div className="loader-spinner">
        <div className="spinner-ring"></div>
        <div className="spinner-ring"></div>
        <div className="spinner-ring"></div>
      </div>
      <p className="loader-text">{text}</p>
      <div className="loader-steps">
        <span className="step active">Segmentation</span>
        <span className="step-arrow">&rarr;</span>
        <span className="step">Enhancement</span>
        <span className="step-arrow">&rarr;</span>
        <span className="step">Classification</span>
        <span className="step-arrow">&rarr;</span>
        <span className="step">Grad-CAM</span>
      </div>
    </div>
  );
}

export default Loader;
