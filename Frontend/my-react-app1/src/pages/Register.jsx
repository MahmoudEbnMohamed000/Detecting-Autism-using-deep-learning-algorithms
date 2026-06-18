import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { autismApi } from "../api";
import "./Auth.css";
import brain from "../assets/Image.png";

function Register() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    age: "",
    gender: "",
    userType: "",
  });

  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm({ ...form, [name]: value });
  };

  const handleRegister = async () => {
    setLoading(true);
    setErrors({});

    try {
      const data = await autismApi.register(form);

      if (data.success) {
        localStorage.setItem("token", data.token);
        localStorage.setItem("user", JSON.stringify(data.user));
        localStorage.setItem("loggedIn", "true");

        window.dispatchEvent(new Event("storage"));
        navigate("/profile");
      } else {
        setErrors({ general: data.message || "فشل التسجيل" });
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
        <div className="auth-card register-card">
          <h2>{t("register")}</h2>

          {errors.general && (
            <p className="error-text" style={{ textAlign: "center", marginBottom: "15px" }}>
              {errors.general}
            </p>
          )}

          <div className="input-field">
            <label>{t("name")}</label>
            <div className="input-group">
              <i className="fas fa-user"></i>
              <input name="name" onChange={handleChange} placeholder={t("name")} />
            </div>
          </div>

          <div className="input-field">
            <label>{t("email")}</label>
            <div className="input-group">
              <i className="fas fa-envelope"></i>
              <input name="email" type="email" onChange={handleChange} placeholder={t("email")} />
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

          <div className="input-field">
            <label>{t("age")}</label>
            <div className="input-group">
              <i className="fas fa-calendar"></i>
              <input name="age" type="number" onChange={handleChange} placeholder={t("age")} />
            </div>
          </div>

          <div className="input-field">
            <label>{t("gender")}</label>
            <div className="input-group">
              <i className="fas fa-venus-mars"></i>
              <select name="gender" onChange={handleChange} value={form.gender}>
                <option value="">{t("gender")}</option>
                <option value="Male">{t("male")}</option>
                <option value="Female">{t("female")}</option>
              </select>
            </div>
          </div>

          <div className="input-field">
            <label>{t("userType")}</label>
            <div className="input-group">
              <i className="fas fa-users"></i>
              <select name="userType" onChange={handleChange} value={form.userType}>
                <option value="">{t("userType")}</option>
                <option value="Self">{t("self")}</option>
                <option value="Parent">{t("parent")}</option>
                <option value="Doctor">{t("doctor")}</option>
              </select>
            </div>
          </div>

          <button className="auth-btn" onClick={handleRegister} disabled={loading}>
            {loading ? "جاري إنشاء الحساب..." : t("register")}
          </button>

          <div className="auth-footer">
            {t("alreadyAccount")} <Link to="/login">{t("login")}</Link>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Register;