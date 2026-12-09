const mongoose = require('mongoose');

const quizSchema = new mongoose.Schema({
  algorithmId: { type: String, required: true }, // maps to algorithm slug/id
  question: { type: String, required: true },
  options: [{ type: String, required: true }],
  correctOptionIndex: { type: Number, required: true },
  explanation: { type: String }
});

module.exports = mongoose.model('Quiz', quizSchema);
