function ResultCard({ title, children }) {
  return (
    <div className="result-card glass">
      <h3 className="result-card-title">{title}</h3>
      <div className="result-card-content">{children}</div>
    </div>
  );
}

export default ResultCard;
