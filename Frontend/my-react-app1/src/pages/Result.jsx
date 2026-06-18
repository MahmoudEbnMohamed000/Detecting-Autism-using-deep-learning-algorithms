import { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useTranslation } from "react-i18next";
import "./Result.css";

const Result = () => {
    const { t } = useTranslation();
    const location = useLocation();
    const navigate = useNavigate();
    
    const [prediction, setPrediction] = useState(null);

    useEffect(() => {
        // جلب النتيجة من الـ navigation state أو localStorage
        if (location.state) {
            setPrediction(location.state);
        } else {
            const savedPrediction = localStorage.getItem('lastPrediction');
            if (savedPrediction) {
                setPrediction(JSON.parse(savedPrediction));
            }
        }
    }, [location.state]);

    if (!prediction) {
        return (
            <div className="result-page">
                <div className="result-card">
                    <h2>{t("resultTitle") || "نتيجة التحليل"}</h2>
                    <p>لم يتم العثور على نتيجة. يرجى رفع صورة جديدة.</p>
                    <button onClick={() => navigate('/upload')} className="retry-btn">
                        {t("analyzeAnother") || "تحليل صورة أخرى"}
                    </button>
                </div>
            </div>
        );
    }

    const isAutistic = prediction.prediction === "AUTISTIC";

    return (
        <div className="result-page">
            <div className="result-card">
                <h2>{t("resultTitle") || "نتيجة التحليل"}</h2>

                <div className={`prediction-badge ${isAutistic ? 'warning' : 'success'}`}>
                    {isAutistic ? '⚠️ ' : '✅ '}
                    {isAutistic ? t("autismDetected") || "تم اكتشاف التوحد" : "غير مصاب بالتوحد"}
                </div>

                <div className="confidence-section">
                    <h3>نسبة الثقة</h3>
                    <div className="progress-bar">
                        <div 
                            className="progress-fill"
                            style={{ width: `${prediction.confidence * 100}%` }}
                        ></div>
                    </div>
                    <p><strong>{(prediction.confidence * 100).toFixed(1)}%</strong></p>
                </div>

                <div className="probabilities-section">
                    <h3>الاحتمالات</h3>
                    <div className="prob-item">
                        <span>توحد (Autistic)</span>
                        <div className="prob-bar">
                            <div style={{ width: `${prediction.probabilities.AUTISTIC * 100}%` }}></div>
                        </div>
                        <span>{(prediction.probabilities.AUTISTIC * 100).toFixed(1)}%</span>
                    </div>
                    <div className="prob-item">
                        <span>غير توحد (Non-Autistic)</span>
                        <div className="prob-bar">
                            <div style={{ width: `${prediction.probabilities.NON_AUTISTIC * 100}%` }}></div>
                        </div>
                        <span>{(prediction.probabilities.NON_AUTISTIC * 100).toFixed(1)}%</span>
                    </div>
                </div>

                {prediction.image_url && (
                    <div style={{ margin: "20px 0" }}>
                        <img 
                            src={`http://localhost:8000${prediction.image_url}`} 
                            alt="Analyzed" 
                            style={{ maxWidth: "100%", borderRadius: "12px" }} 
                        />
                    </div>
                )}

                <div className="disclaimer">
                    ⚠️ هذه أداة فحص مبدئية فقط. يرجى استشارة متخصص للتشخيص الدقيق.
                </div>

                <button onClick={() => navigate('/upload')} className="retry-btn">
                    {t("analyzeAnother") || "تحليل صورة أخرى"}
                </button>
            </div>
        </div>
    );
};

export default Result;