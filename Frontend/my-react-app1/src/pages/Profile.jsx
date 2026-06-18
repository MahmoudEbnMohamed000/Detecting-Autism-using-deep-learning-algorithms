import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import "./Profile.css";

function Profile() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [avatar, setAvatar] = useState(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    const loggedIn = localStorage.getItem("loggedIn");
    if (!loggedIn) {
      navigate("/login");
      return;
    }

    const userData = JSON.parse(localStorage.getItem("user") || "{}");
    setUser(userData);

    const savedAvatar = localStorage.getItem("avatar");
    setAvatar(savedAvatar);
  }, [navigate]);

  const handleAvatarClick = () => {
    fileInputRef.current.click();
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        const base64 = reader.result;
        setAvatar(base64);
        localStorage.setItem("avatar", base64);
        window.dispatchEvent(new Event("storage"));
      };
      reader.readAsDataURL(file);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    localStorage.removeItem("loggedIn");
    localStorage.removeItem("avatar");
    localStorage.removeItem("lastPrediction");
    window.dispatchEvent(new Event("storage"));
    navigate("/login");
  };

  if (!user) {
    return <div className="profile-loading">جار التحميل...</div>;
  }

  return (
    <div className="profile-page">
      <div className="profile-container">
        <div className="avatar-section">
          <div className="avatar-wrapper" onClick={handleAvatarClick}>
            {avatar ? (
              <img src={avatar} alt="Profile" className="profile-avatar" />
            ) : (
              <div className="profile-avatar default-avatar">
                <i className="fas fa-user"></i>
              </div>
            )}
            <div className="camera-overlay">
              <i className="fas fa-camera"></i>
            </div>
          </div>
          <input
            type="file"
            ref={fileInputRef}
            style={{ display: "none" }}
            accept="image/*"
            onChange={handleFileChange}
          />
          <p className="change-photo-text" onClick={handleAvatarClick}>
            {t("changePhoto")}
          </p>
        </div>

        <div className="info-section">
          <div className="info-row">
            <span className="info-label">{t("name")}:</span>
            <span className="info-value">{user.name || "—"}</span>
          </div>
          <div className="info-row">
            <span className="info-label">{t("email")}:</span>
            <span className="info-value">{user.email || "—"}</span>
          </div>
          <div className="info-row">
            <span className="info-label">{t("age")}:</span>
            <span className="info-value">{user.age || "—"}</span>
          </div>
          <div className="info-row">
            <span className="info-label">{t("gender")}:</span>
            <span className="info-value">{user.gender ? t(user.gender.toLowerCase()) : "—"}</span>
          </div>
          <div className="info-row">
            <span className="info-label">{t("userType")}:</span>
            <span className="info-value">{user.userType ? t(user.userType.toLowerCase()) : "—"}</span>
          </div>

          <button className="logout-btn-profile" onClick={handleLogout}>
            <i className="fas fa-sign-out-alt"></i> {t("logout")}
          </button>
        </div>
      </div>
    </div>
  );
}

export default Profile;