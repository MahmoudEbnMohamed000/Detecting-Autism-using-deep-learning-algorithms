import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import dotenv from 'dotenv';

dotenv.config();

const users = new Map(); // تخزين مؤقت

export const register = async (req, res) => {
  try {
    console.log("📥 Register Request Body:", req.body);

    const { name, email, password, age, gender, userType } = req.body;

    if (!name || !email || !password || !age || !gender || !userType) {
      console.log("❌ Missing fields");
      return res.status(400).json({ success: false, message: 'All fields are required' });
    }

    if (users.has(email)) {
      console.log("❌ Email already exists");
      return res.status(400).json({ success: false, message: 'This email is already registered' });
    }

    const hashedPassword = await bcrypt.hash(password, 10);

    const user = {
      id: Date.now().toString(),
      name,
      email: email.toLowerCase(),
      password: hashedPassword,
      age: parseInt(age),
      gender,
      userType
    };

    users.set(email, user);

    const token = jwt.sign(
      { id: user.id, email: user.email, userType },
      process.env.JWT_SECRET,
      { expiresIn: '7d' }
    );

    console.log("✅ User registered successfully:", email);

    res.status(201).json({
      success: true,
      message: "تم إنشاء الحساب بنجاح",
      token,
      user: { id: user.id, name, email, userType }
    });

  } catch (error) {
    console.error("❌ Register Error Details:", error);
    res.status(500).json({ 
      success: false, 
      message: 'Server error during registration' 
    });
  }
};
export const login = async (req, res) => {
  try {
    const { email, password } = req.body;

    const user = users.get(email);
    if (!user) {
      return res.status(401).json({ 
        success: false, 
        message: 'الإيميل أو كلمة المرور غير صحيحة' 
      });
    }

    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
      return res.status(401).json({ 
        success: false, 
        message: 'الإيميل أو كلمة المرور غير صحيحة' 
      });
    }

    const token = jwt.sign(
      { id: user.id, email: user.email, userType: user.userType },
      process.env.JWT_SECRET,
      { expiresIn: '7d' }
    );

    console.log(`✅ User logged in: ${email}`);

    res.json({
      success: true,
      message: "تم تسجيل الدخول بنجاح",
      token,
      user: { 
        id: user.id, 
        name: user.name, 
        email, 
        userType: user.userType 
      }
    });

  } catch (error) {
    console.error("Login Error:", error);
    res.status(500).json({ success: false, message: 'خطأ في السيرفر' });
  }
};