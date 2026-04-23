import { useEffect, useState } from "react";

const STAGES = [
  { key: "segmentation", label: "Segmentation" },
  { key: "enhancement", label: "Enhancement" },
  { key: "classification", label: "Classification" },
  { key: "gradcam", label: "Grad-CAM" },
];

function Loader({ progress = 0, currentStage = "segmentation", eta = 14, completed = false }) {
  const [displayProgress, setDisplayProgress] = useState(0);

  useEffect(() => {
    const id = requestAnimationFrame(() => setDisplayProgress(progress));
    return () => cancelAnimationFrame(id);
  }, [progress]);

  const activeIndex = STAGES.findIndex((s) => s.key === currentStage);

  const getStageClass = (index) => {
    if (completed || (activeIndex >= 0 && index < activeIndex)) return "step completed";
    if (index === activeIndex && !completed) return "step active";
    return "step";
  };

  return (
    <div className="loader-container">
      <div className="loader-spinner-wrapper">
        <svg className="progress-ring" viewBox="0 0 120 120">
          <defs>
            <linearGradient id="progress-gradient" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#6366f1" />
              <stop offset="50%" stopColor="#8b5cf6" />
              <stop offset="100%" stopColor="#a855f7" />
            </linearGradient>
          </defs>
          <circle className="progress-ring-bg" cx="60" cy="60" r="52" />
          <circle
            className="progress-ring-fill"
            cx="60"
            cy="60"
            r="52"
            strokeDasharray={2 * Math.PI * 52}
            strokeDashoffset={2 * Math.PI * 52 * (1 - displayProgress / 100)}
          />
        </svg>
        <div className="progress-ring-text">
          <span className="progress-percent">{Math.round(displayProgress)}%</span>
        </div>
      </div>

      <p className="loader-text">
        {completed ? "Analysis Complete" : `Analyzing X-ray...`}
      </p>

      {!completed && eta > 0 && (
        <p className="loader-eta">ETA: {eta}s remaining</p>
      )}

      <div className="progress-bar-track">
        <div
          className="progress-bar-fill"
          style={{ width: `${displayProgress}%` }}
        />
      </div>

      <div className="loader-steps">
        {STAGES.map((stage, i) => (
          <div key={stage.key} className="step-group">
            {i > 0 && (
              <span className={`step-connector ${i <= activeIndex || completed ? "done" : ""}`} />
            )}
            <span className={getStageClass(i)}>
              {(completed || (activeIndex >= 0 && i < activeIndex)) && (
                <span className="step-check">&#10003; </span>
              )}
              {stage.label}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default Loader;
