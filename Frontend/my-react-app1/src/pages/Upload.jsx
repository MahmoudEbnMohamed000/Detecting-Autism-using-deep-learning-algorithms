import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { autismApi } from "../api";
import "./Upload.css";

function Upload() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImage(file);
      setPreview(URL.createObjectURL(file));
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) {
      setImage(file);
      setPreview(URL.createObjectURL(file));
    }
  };

const handleAnalyze = async () => {
  if (!image) {
    alert("يرجى رفع صورة أولاً");
    return;
  }

  const token = localStorage.getItem("token");
  
  // Debugging
  console.log("=== DEBUG TOKEN ===");
  console.log("Token from localStorage:", token);
  console.log("Token length:", token ? token.length : 0);

  if (!token) {
    alert("يرجى تسجيل الدخول أولاً");
    navigate("/login");
    return;
  }

  setLoading(true);

  try {
    const result = await autismApi.predictImage(image, token);
    localStorage.setItem("lastPrediction", JSON.stringify(result));
    navigate("/result", { state: result });
  } catch (error) {
    console.error("❌ Full Error:", error);
    alert("فشل التحليل: " + (error.message || "Unknown error"));
  } finally {
    setLoading(false);
  }
};
  return (
    <div className="upload-page">
      <div className="upload-box">
        <h2>{t("uploadImage")}</h2>

        <div
          className="drop-area"
          onDragOver={(e) => e.preventDefault()}
          onDrop={handleDrop}
        >
          {preview ? (
            <img 
              src={preview} 
              alt="preview" 
              style={{ maxWidth: "100%", maxHeight: "320px", borderRadius: "12px" }} 
            />
          ) : (
            <>📂 {t("dragDrop")}</>
          )}
        </div>

        <p className="or-text">{t("or")}</p>
        <input type="file" accept="image/*" onChange={handleFileChange} />

        {image && <p className="file-name">📷 {image.name}</p>}

        <button onClick={handleAnalyze} disabled={loading || !image}>
          {loading ? t("analyzing") : t("analyze")}
        </button>

        {loading && <div className="spinner"></div>}
      </div>
    </div>
  );
}

export default Upload;