import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';

import authRoutes from './routes/authRoutes.js';
import predictionRoutes from './routes/predictionRoutes.js';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 8000;
const __dirname = path.dirname(fileURLToPath(import.meta.url));

// Middleware
app.use(cors({
  origin: [
    'http://localhost:5173',
    'http://localhost:3000',
    'http://localhost:80',
    'http://localhost:81',           // ← أضف ده
    'http://127.0.0.1:80',
    'http://127.0.0.1:81',
    'http://autismscan.local',
    'http://autismscan.local:80',
    'http://autismscan.local:81'
  ],
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization']
}));

app.use(express.json());
app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

// Routes
app.use('/api/auth', authRoutes);
app.use('/api', predictionRoutes);

app.get('/api/health', (req, res) => {
  res.json({ status: 'OK', message: 'AutismScan Backend is running' });
});

app.listen(PORT, () => {
  console.log(`🚀 Server is running on http://localhost:${PORT}`);
});