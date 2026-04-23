import { useState } from "react";
import UploadBox from "../components/UploadBox";
import ResultCard from "../components/ResultCard";
import Loader from "../components/Loader";
import { predict, submitReview } from "../services/api";
import { FiSend } from "react-icons/fi";

function Predict({ token, user }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [reviewForm, setReviewForm] = useState({ rating: 5, feedback: "", prediction_accurate: null });
  const [reviewSent, setReviewSent] = useState(false);

  const handlePredict = async () => {
    if (!file) return;
    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("image", file);

    try {
      const res = await predict(formData);
      setResult(res.data);
    } catch (err) {
      const msg = err.response?.data?.error || "Prediction failed. Please try again.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleReview = async (e) => {
    e.preventDefault();
    try {
      await submitReview(reviewForm);
      setReviewSent(true);
    } catch {
      alert("Failed to submit review.");
    }
  };

  const getTopPredictions = (preds) => {
    if (!preds) return [];
    return Object.entries(preds)
      .sort(([, a], [, b]) => b - a)
      .slice(0, 5);
  };

  return (
    <div className="predict-page">
      <div className="predict-header">
        <h1>Analyze Chest X-Ray</h1>
        <p>Upload a chest X-ray image to detect potential diseases using our AI pipeline.</p>
        {!token && (
          <div className="guest-notice glass">
            Guest users are limited to 1 prediction. Sign up for unlimited access.
          </div>
        )}
      </div>

      <div className="predict-upload-section">
        <UploadBox onFileSelect={setFile} disabled={loading} />
        <button
          className="btn btn-primary btn-lg predict-btn"
          onClick={handlePredict}
          disabled={!file || loading}
        >
          {loading ? "Analyzing..." : "Run Analysis"}
        </button>
      </div>

      {loading && <Loader />}

      {error && <div className="error-banner glass">{error}</div>}

      {result && (
        <div className="results-section">
          <h2 className="section-title">Analysis Results</h2>

          <div className="images-grid">
            <ResultCard title="Segmented Image">
              <img
                src={`data:image/png;base64,${result.segmented_image}`}
                alt="Segmented"
                className="result-image"
              />
            </ResultCard>
            <ResultCard title="Enhanced Image (CLAHE)">
              <img
                src={`data:image/png;base64,${result.enhanced_image}`}
                alt="Enhanced"
                className="result-image"
              />
            </ResultCard>
          </div>

          <div className="predictions-grid">
            {["DenseNet", "ConvNeXt", "Hybrid"].map((model) => (
              <ResultCard key={model} title={`${model} Predictions`}>
                <table className="predictions-table">
                  <thead>
                    <tr>
                      <th>Disease</th>
                      <th>Probability</th>
                    </tr>
                  </thead>
                  <tbody>
                    {getTopPredictions(result.predictions[model]).map(([disease, prob]) => (
                      <tr key={disease}>
                        <td>{disease.replace(/_/g, " ")}</td>
                        <td>
                          <div className="prob-bar-container">
                            <div
                              className="prob-bar"
                              style={{ width: `${Math.min(prob, 100)}%` }}
                            ></div>
                            <span className="prob-value">{prob}%</span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {result.predictions[model] && (
                  <details className="all-predictions">
                    <summary>View all predictions</summary>
                    <table className="predictions-table predictions-table-full">
                      <tbody>
                        {Object.entries(result.predictions[model])
                          .sort(([, a], [, b]) => b - a)
                          .map(([disease, prob]) => (
                            <tr key={disease}>
                              <td>{disease.replace(/_/g, " ")}</td>
                              <td>{prob}%</td>
                            </tr>
                          ))}
                      </tbody>
                    </table>
                  </details>
                )}
              </ResultCard>
            ))}
          </div>

          <div className="gradcam-grid">
            <ResultCard title="Grad-CAM: DenseNet121">
              <img
                src={`data:image/png;base64,${result.gradcam.DenseNet}`}
                alt="DenseNet Grad-CAM"
                className="result-image"
              />
            </ResultCard>
            <ResultCard title="Grad-CAM: ConvNeXt">
              <img
                src={`data:image/png;base64,${result.gradcam.ConvNeXt}`}
                alt="ConvNeXt Grad-CAM"
                className="result-image"
              />
            </ResultCard>
          </div>

          <div className="review-section">
            <ResultCard title="Share Your Feedback">
              {reviewSent ? (
                <p className="review-thanks">Thank you for your feedback!</p>
              ) : (
                <form className="review-form" onSubmit={handleReview}>
                  <div className="form-group">
                    <label>Rating</label>
                    <div className="star-rating">
                      {[1, 2, 3, 4, 5].map((star) => (
                        <button
                          key={star}
                          type="button"
                          className={`star ${reviewForm.rating >= star ? "active" : ""}`}
                          onClick={() => setReviewForm({ ...reviewForm, rating: star })}
                        >
                          &#9733;
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="form-group">
                    <label>Was the prediction accurate?</label>
                    <div className="accuracy-btns">
                      {[true, false].map((val) => (
                        <button
                          key={String(val)}
                          type="button"
                          className={`btn btn-sm ${reviewForm.prediction_accurate === val ? "btn-primary" : "btn-ghost"}`}
                          onClick={() => setReviewForm({ ...reviewForm, prediction_accurate: val })}
                        >
                          {val ? "Yes" : "No"}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="form-group">
                    <label>Additional Feedback</label>
                    <textarea
                      value={reviewForm.feedback}
                      onChange={(e) => setReviewForm({ ...reviewForm, feedback: e.target.value })}
                      placeholder="Share your thoughts..."
                      rows={3}
                    />
                  </div>
                  <button type="submit" className="btn btn-primary">
                    Submit Feedback <FiSend />
                  </button>
                </form>
              )}
            </ResultCard>
          </div>
        </div>
      )}
    </div>
  );
}

export default Predict;
