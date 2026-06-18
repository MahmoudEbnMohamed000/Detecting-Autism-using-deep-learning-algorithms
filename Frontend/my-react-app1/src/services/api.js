// src/services/api.js
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const autismApi = {
    // تنبؤ على صورة واحدة
    async predictImage(file) {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            body: formData,
        });
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }
        
        return response.json();
    },
    
    // فحص صحة الخادم
    async healthCheck() {
        const response = await fetch(`${API_BASE_URL}/health`);
        return response.json();
    }
};