const express = require('express');
const Algorithm = require('../models/Algorithm');

const router = express.Router();

// GET /api/algorithms
router.get('/', async (req, res) => {
  try {
    const algorithms = await Algorithm.find();
    res.json(algorithms);
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

// GET /api/algorithms/:id
router.get('/:id', async (req, res) => {
  try {
    const algorithm = await Algorithm.findById(req.params.id);
    if (!algorithm) return res.status(404).json({ error: 'Algorithm not found' });
    res.json(algorithm);
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

module.exports = router;
