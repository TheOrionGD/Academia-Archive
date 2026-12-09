const express = require('express');
const User = require('../models/User');
const Badge = require('../models/Badge');
const Session = require('../models/Session');
const authMiddleware = require('../middleware/auth');

const router = express.Router();

// GET /api/user/profile
router.get('/profile', authMiddleware, async (req, res) => {
  try {
    const user = await User.findById(req.userId).select('-passwordHash');
    if (!user) return res.status(404).json({ error: 'User not found' });
    res.json({
      _id: user._id,
      username: user.username,
      email: user.email,
      totalXp: user.totalXp,
      studyTimeMinutes: user.studyTimeMinutes,
      level: user.level,
      enrolledDomains: user.enrolledDomains
    });
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

// GET /api/user/badges
router.get('/badges', authMiddleware, async (req, res) => {
  try {
    const user = await User.findById(req.userId).populate('badges');
    const userBadgeIds = user.badges.map(b => b._id.toString());

    // Get all badges and mark earned ones
    const allBadges = await Badge.find();
    const result = allBadges.map(badge => ({
      _id: badge._id,
      name: badge.name,
      description: badge.description,
      imageUrl: badge.imageUrl,
      tier: badge.tier,
      earnedDate: userBadgeIds.includes(badge._id.toString()) ? new Date().toISOString() : null
    }));

    res.json(result);
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

// GET /api/user/sessions
router.get('/sessions', authMiddleware, async (req, res) => {
  try {
    const sessions = await Session.find({ userId: req.userId }).sort({ createdAt: -1 });
    res.json(sessions.map(s => ({
      id: s._id,
      durationMinutes: s.durationMinutes,
      xpEarned: s.xpEarned,
      algorithmsLearned: s.algorithmsLearned,
      quizzesCompleted: s.quizzesCompleted,
      accuracy: s.accuracy
    })));
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

// POST /api/user/sessions
router.post('/sessions', authMiddleware, async (req, res) => {
  try {
    const { durationMinutes, xpEarned, algorithmsLearned, quizzesCompleted, accuracy } = req.body;
    const session = new Session({
      userId: req.userId,
      durationMinutes,
      xpEarned,
      algorithmsLearned,
      quizzesCompleted,
      accuracy
    });
    await session.save();

    // Update user study time
    await User.findByIdAndUpdate(req.userId, {
      $inc: { studyTimeMinutes: durationMinutes, totalXp: xpEarned }
    });

    res.status(201).json({ success: true });
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

// PUT /api/user/onboarding
router.put('/onboarding', authMiddleware, async (req, res) => {
  try {
    const { enrolledDomains, dailyGoalMinutes } = req.body;
    await User.findByIdAndUpdate(req.userId, { enrolledDomains, dailyGoalMinutes });
    res.json({ success: true });
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

module.exports = router;
