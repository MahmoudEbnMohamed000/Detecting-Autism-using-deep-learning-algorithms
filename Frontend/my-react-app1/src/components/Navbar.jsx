import { NavLink, Link } from "react-router-dom";
import { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import "./Navbar.css";

function Navbar() {
  const { t, i18n } = useTranslation();
  const [dark, setDark] = useState(() => localStorage.getItem("theme") === "dark");
  const [lang, setLang] = useState(localStorage.getItem("language") || "en");
  const [avatar, setAvatar] = useState(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  const updateUserState = () => {
    const loggedIn = localStorage.getItem("loggedIn") === "true";
    setIsLoggedIn(loggedIn);

    if (loggedIn) {
      const savedAvatar = localStorage.getItem("avatar");
      setAvatar(savedAvatar);
    } else {
      setAvatar(null);
    }
  };

  useEffect(() => {
    updateUserState();
    window.addEventListener("storage", updateUserState);
    return () => window.removeEventListener("storage", updateUserState);
  }, []);

  useEffect(() => {
    document.body.classList.add(dark ? "dark" : "light");
    document.body.classList.remove(dark ? "light" : "dark");
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);

  useEffect(() => {
    i18n.changeLanguage(lang);
    localStorage.setItem("language", lang);
  }, [lang, i18n]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    localStorage.removeItem("loggedIn");
    localStorage.removeItem("avatar");
    window.dispatchEvent(new Event("storage"));
  };

  const handleLanguageChange = (e) => {
    setLang(e.target.value);
  };

  return (
    <nav className="navbar">
      <div className="logo">{t("appName")}</div>

      <div className="nav-center">
        <NavLink to="/" className="nav-link">{t("home")}</NavLink>
        <NavLink to="/upload" className="nav-link">{t("upload")}</NavLink>
        <NavLink to="/result" className="nav-link">{t("result")}</NavLink>
      </div>

      <div className="nav-right">
        <select className="language-select" value={lang} onChange={handleLanguageChange}>
          <option value="en">🇬🇧 English</option>
          <option value="ar">🇸🇦 العربية</option>
          <option value="fr">🇫🇷 Français</option>
          <option value="de">🇩🇪 Deutsch</option>
          <option value="zh">🇨🇳 中文</option>
        </select>

        <button className="theme-btn" onClick={() => setDark(!dark)}>
          {dark ? <i className="fas fa-sun"></i> : <i className="fas fa-moon"></i>}
        </button>

        {!isLoggedIn ? (
          <>
            <Link to="/login" className="btn">{t("login")}</Link>
            <Link to="/register" className="btn btn-register">{t("register")}</Link>
          </>
        ) : (
          <>
            <Link to="/profile" className="profile-icon">
              {avatar ? (
                <img src={avatar} alt="Profile" className="nav-avatar" />
              ) : (
                <i className="fas fa-user-circle"></i>
              )}
            </Link>
            <button onClick={handleLogout} className="btn" style={{background: '#ef4444'}}>
              {t("logout")}
            </button>
          </>
        )}
      </div>
    </nav>
  );
}

export default Navbar;