import { Link, useLocation } from "react-router-dom";
import ThemeToggle from "./ThemeToggle";
import { FiActivity, FiLogOut } from "react-icons/fi";

function Navbar({ user, onLogout, theme, toggleTheme }) {
  const location = useLocation();

  const isActive = (path) => location.pathname === path;

  return (
    <nav className="navbar">
      <div className="nav-container">
        <Link to="/" className="nav-logo">
          <FiActivity className="logo-icon" />
          <span>ChestAI</span>
        </Link>

        <div className="nav-links">
          <Link to="/" className={`nav-link ${isActive("/") ? "active" : ""}`}>
            Home
          </Link>
          <Link to="/predict" className={`nav-link ${isActive("/predict") ? "active" : ""}`}>
            Predict
          </Link>
          <Link to="/about" className={`nav-link ${isActive("/about") ? "active" : ""}`}>
            About
          </Link>
        </div>

        <div className="nav-actions">
          <ThemeToggle theme={theme} toggleTheme={toggleTheme} />
          {user ? (
            <div className="nav-user">
              <span className="user-name">{user.name}</span>
              <button className="btn-icon" onClick={onLogout} title="Logout">
                <FiLogOut />
              </button>
            </div>
          ) : (
            <div className="nav-auth">
              <Link to="/login" className="btn btn-ghost">
                Login
              </Link>
              <Link to="/signup" className="btn btn-primary">
                Sign Up
              </Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
