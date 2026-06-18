import { exec } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';
import { promisify } from 'util';

const execPromise = promisify(exec);
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export const predictImage = async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ success: false, message: 'No image uploaded' });
    }

    const imagePath = req.file.path;
    const imageUrl = `/uploads/${req.file.filename}`;

    // استدعاء سكريبت Python
    const pythonScript = path.join(__dirname, '../AI/predict.py');
    
    const { stdout } = await execPromise(`python "${pythonScript}" "${imagePath}"`);
    
    const result = JSON.parse(stdout.trim());

    if (!result.success) {
      return res.status(500).json(result);
    }

    res.json({
      success: true,
      prediction: result.prediction,
      confidence: result.confidence,
      probabilities: result.probabilities,
      image_url: imageUrl,
      message: "Image analyzed successfully"
    });

  } catch (error) {
    console.error("Prediction Error:", error);
    res.status(500).json({ 
      success: false, 
      message: 'Error during AI prediction' 
    });
  }
};