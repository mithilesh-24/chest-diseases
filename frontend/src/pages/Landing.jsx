import { Link } from "react-router-dom";
import { FiUploadCloud, FiCpu, FiBarChart2, FiShield } from "react-icons/fi";

function Landing() {
  return (
    <div className="landing">
      <section className="hero-section">
        <div className="hero-bg-grid"></div>
        <div className="hero-content">
          <div className="hero-badge">AI-Powered Diagnostics</div>
          <h1 className="hero-title">
            Chest X-Ray <br />
            <span className="gradient-text">Disease Detection</span>
          </h1>
          <p className="hero-description">
            Advanced deep learning pipeline combining TransUNet segmentation, CLAHE enhancement,
            and hybrid DenseNet-ConvNeXt classification for accurate multi-label chest disease detection.
          </p>
          <div className="hero-actions">
            <Link to="/predict" className="btn btn-primary btn-lg">
              Start Analysis
              <FiBarChart2 />
            </Link>
            <Link to="/about" className="btn btn-ghost btn-lg">
              Learn More
            </Link>
          </div>
          <div className="hero-stats">
            <div className="stat">
              <span className="stat-value">8</span>
              <span className="stat-label">Diseases Detected</span>
            </div>
            <div className="stat">
              <span className="stat-value">2</span>
              <span className="stat-label">AI Models</span>
            </div>
            <div className="stat">
              <span className="stat-value">Hybrid</span>
              <span className="stat-label">Prediction</span>
            </div>
          </div>
        </div>
      </section>

      <section className="features-section">
        <h2 className="section-title">How It Works</h2>
        <div className="features-grid">
          <div className="feature-card glass">
            <div className="feature-icon">
              <FiUploadCloud />
            </div>
            <h3>Upload X-Ray</h3>
            <p>Upload a chest X-ray image in PNG or JPEG format for instant analysis.</p>
          </div>
          <div className="feature-card glass">
            <div className="feature-icon">
              <FiCpu />
            </div>
            <h3>AI Processing</h3>
            <p>TransUNet segments the lung region, followed by CLAHE contrast enhancement.</p>
          </div>
          <div className="feature-card glass">
            <div className="feature-icon">
              <FiBarChart2 />
            </div>
            <h3>Classification</h3>
            <p>DenseNet121 and ConvNeXt analyze the enhanced image with hybrid prediction fusion.</p>
          </div>
          <div className="feature-card glass">
            <div className="feature-icon">
              <FiShield />
            </div>
            <h3>Explainable AI</h3>
            <p>Grad-CAM heatmaps highlight the regions influencing each model's decision.</p>
          </div>
        </div>
      </section>

      <section className="pipeline-section">
        <h2 className="section-title">ML Pipeline</h2>
        <div className="pipeline glass">
          <div className="pipeline-step">
            <div className="step-num">1</div>
            <div className="step-info">
              <h4>Input</h4>
              <p>Chest X-Ray Image</p>
            </div>
          </div>
          <div className="pipeline-arrow">&rarr;</div>
          <div className="pipeline-step">
            <div className="step-num">2</div>
            <div className="step-info">
              <h4>Segmentation</h4>
              <p>TransUNet (.h5)</p>
            </div>
          </div>
          <div className="pipeline-arrow">&rarr;</div>
          <div className="pipeline-step">
            <div className="step-num">3</div>
            <div className="step-info">
              <h4>ROI Extract</h4>
              <p>Lung Region</p>
            </div>
          </div>
          <div className="pipeline-arrow">&rarr;</div>
          <div className="pipeline-step">
            <div className="step-num">4</div>
            <div className="step-info">
              <h4>Enhancement</h4>
              <p>CLAHE</p>
            </div>
          </div>
          <div className="pipeline-arrow">&rarr;</div>
          <div className="pipeline-step">
            <div className="step-num">5</div>
            <div className="step-info">
              <h4>Classification</h4>
              <p>DenseNet + ConvNeXt</p>
            </div>
          </div>
          <div className="pipeline-arrow">&rarr;</div>
          <div className="pipeline-step">
            <div className="step-num">6</div>
            <div className="step-info">
              <h4>Grad-CAM</h4>
              <p>Explainability</p>
            </div>
          </div>
        </div>
      </section>

      <footer className="footer">
        <p>&copy; 2024 ChestAI &mdash; AI-Powered Chest X-Ray Disease Detection</p>
      </footer>
    </div>
  );
}

export default Landing;
