const mongoose = require('mongoose');

const badgeSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: { type: String, required: true },
  imageUrl: { type: String, default: '' },
  tier: { type: String, enum: ['Bronze', 'Silver', 'Gold'], default: 'Bronze' },
  criteria: { type: String } // e.g. "Score 100% on Quick Sort quiz"
});

module.exports = mongoose.model('Badge', badgeSchema);
