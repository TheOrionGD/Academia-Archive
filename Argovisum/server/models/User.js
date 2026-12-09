const mongoose = require('mongoose');

const userSchema = new mongoose.Schema({
  username: { type: String, required: true, unique: true, trim: true },
  email: { type: String, required: true, unique: true, lowercase: true },
  passwordHash: { type: String, required: true },
  totalXp: { type: Number, default: 0 },
  level: { type: Number, default: 1 },
  studyTimeMinutes: { type: Number, default: 0 },
  enrolledDomains: [{ type: String }],
  dailyGoalMinutes: { type: Number, default: 30 },
  badges: [{ type: mongoose.Schema.Types.ObjectId, ref: 'Badge' }],
  createdAt: { type: Date, default: Date.now }
});

module.exports = mongoose.model('User', userSchema);
