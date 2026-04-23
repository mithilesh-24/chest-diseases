import { FiGithub, FiMail, FiBookOpen } from "react-icons/fi";

function About() {
  return (
    <div className="about-page">
      <section className="about-hero">
        <h1>About <span className="gradient-text">ChestAI</span></h1>
        <p className="about-subtitle">
          An AI-powered chest X-ray disease detection system built as part of an academic research project.
        </p>
      </section>

      <section className="about-content">
        <div className="about-card glass">
          <h2>Project Overview</h2>
          <p>
            ChestAI uses a multi-stage deep learning pipeline to detect 8 thoracic
            diseases from chest X-ray images. The system combines segmentation,
            enhancement, and classification techniques to provide accurate and explainable results.
          </p>
          <ul className="tech-list">
            <li><strong>TransUNet</strong> &mdash; Lung segmentation for ROI extraction</li>
            <li><strong>CLAHE</strong> &mdash; Contrast enhancement for better feature visibility</li>
            <li><strong>DenseNet121</strong> &mdash; Dense convolutional classification network</li>
            <li><strong>ConvNeXt</strong> &mdash; Modern convolutional architecture</li>
            <li><strong>Grad-CAM</strong> &mdash; Visual explanations for model decisions</li>
          </ul>
        </div>

        <div className="about-card glass">
          <h2>Diseases Detected</h2>
          <div className="disease-grid">
            {[
              "Atelectasis", "Cardiomegaly", "Effusion", "Infiltration",
              "Mass", "Nodule", "Pneumonia", "Pneumothorax",
            ].map((d) => (
              <span key={d} className="disease-tag">{d}</span>
            ))}
          </div>
        </div>

        <div className="about-card glass">
          <h2>Technology Stack</h2>
          <div className="stack-grid">
            <div className="stack-item">
              <h4>Backend</h4>
              <p>Flask, Python, PyTorch, TensorFlow, OpenCV</p>
            </div>
            <div className="stack-item">
              <h4>Frontend</h4>
              <p>React, Vite, Axios</p>
            </div>
            <div className="stack-item">
              <h4>Database</h4>
              <p>MongoDB Atlas</p>
            </div>
            <div className="stack-item">
              <h4>Auth</h4>
              <p>JWT, bcrypt</p>
            </div>
          </div>
        </div>

        <div className="about-card glass">
          <h2>Team</h2>
          <div className="team-grid">
            <div className="team-member">
              <div className="member-avatar">M</div>
              <h4>Mithilesh</h4>
              <p>Developer & Researcher</p>
            </div>
          </div>
        </div>
      </section>

      <section className="about-links">
        <a href="#" className="about-link glass">
          <FiBookOpen />
          <span>Documentation</span>
        </a>
        <a href="#" className="about-link glass">
          <FiGithub />
          <span>Source Code</span>
        </a>
        <a href="#" className="about-link glass">
          <FiMail />
          <span>Contact</span>
        </a>
      </section>
    </div>
  );
}

export default About;
