import { useNavigate } from "react-router-dom";
import { FaBrain, FaLock, FaBolt } from "react-icons/fa";
import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import "./Home.css";

function Home() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  useEffect(() => {
    const cards = document.querySelectorAll(".card");
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("show");
          }
        });
      },
      { threshold: 0.2 }
    );
    cards.forEach((card) => observer.observe(card));
    return () => observer.disconnect();
  }, []);

  const handleStart = () => {
    navigate("/login");
  };

  return (
    <div className="home">
      <div className="hero">
        <video
          className="hero-video"
          src="/video.mp4"
          autoPlay
          muted
          loop
          playsInline
        />
        <div className="overlay"></div>
        <div className="particles">
          {[...Array(12)].map((_, i) => (
            <span key={i}></span>
          ))}
        </div>
        <div className="hero-content">
          <h1>{t("earlyDetection")}</h1>
          <p>{t("description")}</p>
          <button onClick={handleStart} className="get-started-btn">
            {t("getStarted")}
          </button>
        </div>
      </div>

      <div className="features">
        <div className="card">
          <FaBrain className="icon" />
          <h3>{t("aiAnalysis")}</h3>
          <p>{t("aiDesc")}</p>
        </div>
        <div className="card">
          <FaLock className="icon" />
          <h3>{t("secure")}</h3>
          <p>{t("secureDesc")}</p>
        </div>
        <div className="card">
          <FaBolt className="icon" />
          <h3>{t("fastResult")}</h3>
          <p>{t("fastDesc")}</p>
        </div>
      </div>
    </div>
  );
}

export default Home;