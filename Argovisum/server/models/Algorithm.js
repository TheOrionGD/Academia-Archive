const mongoose = require('mongoose');

const algorithmSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: { type: String, required: true },
  category: { type: String, required: true }, // e.g. "Sorting", "Searching", "Graph"
  timeComplexity: {
    best: String,
    average: String,
    worst: String
  },
  spaceComplexity: { type: String },
  useCases: [{ type: String }],
  difficulty: { type: String, enum: ['Beginner', 'Intermediate', 'Advanced'], default: 'Beginner' }
});

module.exports = mongoose.model('Algorithm', algorithmSchema);
