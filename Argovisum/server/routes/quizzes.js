const express = require('express');
const Quiz = require('../models/Quiz');
const Score = require('../models/Score');
const User = require('../models/User');
const Badge = require('../models/Badge');
const authMiddleware = require('../middleware/auth');

const router = express.Router();

// GET /api/quizzes/:algorithmId
router.get('/:algorithmId', async (req, res) => {
  try {
    const questions = await Quiz.find({ algorithmId: req.params.algorithmId });
    res.json(questions);
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

// POST /api/quizzes/submit
router.post('/submit', authMiddleware, async (req, res) => {
  try {
    const { algorithmId, score, totalQuestions } = req.body;
    const percentage = (score / totalQuestions) * 100;
    const xpAwarded = Math.round(percentage * 10);

    // Save score
    const newScore = new Score({
      userId: req.userId,
      algorithmId,
      score,
      totalQuestions,
      xpAwarded
    });
    await newScore.save();

    // Update user XP
    const user = await User.findByIdAndUpdate(
      req.userId,
      { $inc: { totalXp: xpAwarded } },
      { new: true }
    );

    // Award badge if 100%
    let earnedBadge = null;
    if (percentage === 100) {
      const badge = await Badge.findOne({ criteria: { $regex: algorithmId, $options: 'i' } });
      if (badge && !user.badges.includes(badge._id)) {
        await User.findByIdAndUpdate(req.userId, { $push: { badges: badge._id } });
        earnedBadge = badge;
      }
    }

    res.json({
      success: true,
      xpAwarded,
      earnedBadge: earnedBadge ? {
        _id: earnedBadge._id,
        name: earnedBadge.name,
        description: earnedBadge.description,
        imageUrl: earnedBadge.imageUrl,
        tier: earnedBadge.tier,
        earnedDate: new Date().toISOString()
      } : null
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Server error' });
  }
});

module.exports = router;
