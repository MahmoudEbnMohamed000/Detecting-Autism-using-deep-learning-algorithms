import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { autismApi } from "../api";
import "./Auth.css";
import brain from "../assets/Image.png";

function Login() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  const [form, setForm] = useState({ email: "", password: "" });
  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleLogin = async () => {
    setLoading(true);
    setErrors({});

    try {
      const data = await autismApi.login(form);

      if (data.success) {
        localStorage.setItem("token", data.token);
        localStorage.setItem("user", JSON.stringify(data.user));
        localStorage.setItem("loggedIn", "true");

        // تحديث الـ Navbar
        window.dispatchEvent(new Event("storage"));
        
        navigate("/upload");
      } else {
        setErrors({ general: data.message || "فشل تسجيل الدخول" });
      }
    } catch (error) {
      setErrors({ general: "حدث خطأ في الاتصال بالسيرفر" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="left-side">
        <img src={brain} alt="Brain AI" className="brain-image" />
        <p className="left-text">{t("empowering")}</p>
      </div>

      <div className="right-side">
        <div className="auth-card">
          <h2>{t("login")}</h2>

          {errors.general && (
            <p className="error-text" style={{ textAlign: "center", marginBottom: "15px" }}>
              {errors.general}
            </p>
          )}

          <div className="input-field">
            <label>{t("email")}</label>
            <div className="input-group">
              <i className="fas fa-envelope"></i>
              <input 
                name="email" 
                type="email"
                onChange={handleChange} 
                placeholder={t("email")} 
              />
            </div>
          </div>

          <div className="input-field">
            <label>{t("password")}</label>
            <div className="input-group">
              <i className="fas fa-lock"></i>
              <input
                type={showPassword ? "text" : "password"}
                name="password"
                onChange={handleChange}
                placeholder={t("password")}
              />
              <i 
                className={`fas ${showPassword ? "fa-eye" : "fa-eye-slash"} eye`} 
                onClick={() => setShowPassword(!showPassword)}
              ></i>
            </div>
          </div>

          <button className="auth-btn" onClick={handleLogin} disabled={loading}>
            {loading ? "جاري تسجيل الدخول..." : t("login")}
          </button>

          <div className="auth-footer">
            {t("noAccount")} <Link to="/register">{t("register")}</Link>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Login;