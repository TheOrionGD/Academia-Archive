const express = require('express');
const User = require('../models/User');

const router = express.Router();

// GET /api/leaderboard?timeRange=Weekly&domain=CS%20%26%20IT
router.get('/', async (req, res) => {
  try {
    // timeRange and domain filtering can be extended with Score records for time-based filtering
    // For now, returns global all-time leaderboard sorted by totalXp
    const users = await User.find()
      .select('username totalXp badges studyTimeMinutes')
      .sort({ totalXp: -1 })
      .limit(50);

    const result = users.map(user => ({
      _id: user._id,
      username: user.username,
      xp: user.totalXp,
      badgesCount: user.badges.length,
      studyTimeMinutes: user.studyTimeMinutes
    }));

    res.json(result);
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

module.exports = router;
