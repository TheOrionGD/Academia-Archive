const express = require('express');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const User = require('../models/User');

const router = express.Router();

// POST /api/auth/register
router.post('/register', async (req, res) => {
  try {
    const { username, email, passwordHash } = req.body;

    const existingUser = await User.findOne({ $or: [{ email }, { username }] });
    if (existingUser) {
      return res.status(400).json({ error: 'User already exists' });
    }

    const salt = await bcrypt.genSalt(10);
    const hashedPassword = await bcrypt.hash(passwordHash, salt);

    const user = new User({
      username,
      email,
      passwordHash: hashedPassword
    });

    await user.save();

    const token = jwt.sign({ userId: user._id }, process.env.JWT_SECRET, { expiresIn: '30d' });

    res.status(201).json({
      token,
      user: {
        _id: user._id,
        username: user.username,
        email: user.email,
        totalXp: user.totalXp,
        studyTimeMinutes: user.studyTimeMinutes,
        level: user.level,
        enrolledDomains: user.enrolledDomains
      }
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Server error' });
  }
});

// POST /api/auth/login
router.post('/login', async (req, res) => {
  try {
    const { email, passwordHash } = req.body;

    const user = await User.findOne({ email });
    if (!user) {
      return res.status(400).json({ error: 'Invalid credentials' });
    }

    const isMatch = await bcrypt.compare(passwordHash, user.passwordHash);
    if (!isMatch) {
      return res.status(400).json({ error: 'Invalid credentials' });
    }

    const token = jwt.sign({ userId: user._id }, process.env.JWT_SECRET, { expiresIn: '30d' });

    res.json({
      token,
      user: {
        _id: user._id,
        username: user.username,
        email: user.email,
        totalXp: user.totalXp,
        studyTimeMinutes: user.studyTimeMinutes,
        level: user.level,
        enrolledDomains: user.enrolledDomains
      }
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Server error' });
  }
});

// GET /api/auth/google
router.get('/google', (req, res) => {
  // Skeleton implementation for Google OAuth redirect
  res.json({
    message: 'Redirecting to Google OAuth login...',
    oauthUrl: 'https://accounts.google.com/o/oauth2/v2/auth?client_id=YOUR_CLIENT_ID'
  });
});

// GET /api/auth/github
router.get('/github', (req, res) => {
  // Skeleton implementation for GitHub OAuth redirect
  res.json({
    message: 'Redirecting to GitHub OAuth login...',
    oauthUrl: 'https://github.com/login/oauth/authorize?client_id=YOUR_CLIENT_ID'
  });
});

module.exports = router;
