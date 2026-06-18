import express from 'express';
import { predictImage } from '../controllers/predictionController.js';
import { authenticateToken } from '../middleware/auth.js';
import { upload } from '../middleware/upload.js';

const router = express.Router();

router.post('/predict', authenticateToken, upload.single('file'), predictImage);

export default router;