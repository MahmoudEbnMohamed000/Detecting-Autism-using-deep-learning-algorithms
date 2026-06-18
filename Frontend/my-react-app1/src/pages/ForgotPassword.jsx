import { useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import "./Auth.css";
import brain from "../assets/Image.png";

function ForgotPassword() {
  const { t } = useTranslation();
  const [email, setEmail] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!email) {
      setError("Email is required");
      return;
    }
    // Simulate password reset email
    setSubmitted(true);
    setError("");
  };

  return (
    <div className="auth-page">
      <div className="left-side">
        <img src={brain} alt="Brain AI" className="brain-image" />
        <p className="left-text">{t("empowering")}</p>
      </div>
      <div className="right-side">
        <div className="auth-card">
          <h2>Reset Password</h2>
          {!submitted ? (
            <form onSubmit={handleSubmit}>
              <div className="input-field">
                <label>{t("email")}</label>
                <div className={`input-group ${error ? "error" : ""}`}>
                  <i className="fas fa-envelope"></i>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder={t("email")}
                  />
                </div>
                {error && <p className="error-text">{error}</p>}
              </div>
              <button type="submit" className="auth-btn">
                Send Reset Link
              </button>
            </form>
          ) : (
            <div className="success-message">
              <i className="fas fa-check-circle"></i>
              <p>Password reset link sent to {email}</p>
              <Link to="/login" className="auth-btn-link">Back to Login</Link>
            </div>
          )}
          <div className="auth-footer">
            <Link to="/login">← Back to Login</Link>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ForgotPassword;