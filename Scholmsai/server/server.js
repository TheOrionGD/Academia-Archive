// At the very top of server.js
import dotenv from 'dotenv';
dotenv.config();

import express from 'express';
import mongoose from 'mongoose';
import cors from 'cors';
import bodyParser from 'body-parser';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

// Note: In ES Modules, we must include the file extension .js
import { User, Course, Progress, ChatSession } from './models.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware - Enable CORS for all origins to prevent connection blocks
app.use(cors({
    origin: '*', 
    methods: ['GET', 'POST', 'PUT', 'DELETE']
}));
app.use(bodyParser.json({ limit: '50mb' }));

// --- Request Logger Middleware ---
app.use((req, res, next) => {
    console.log(`[${new Date().toLocaleTimeString()}] 📡 ${req.method} ${req.url}`);
    next();
});

/**
 * DATABASE CONFIGURATION
 * All sensitive information is pulled from process.env.
 */
const ATLAS_URI = process.env.MONGODB_URI;
const LOCAL_URI = process.env.LOCAL_MONGODB_URI || 'mongodb://127.0.0.1:27017/smartlms';

const connectWithFallback = async () => {
    console.log('------------------------------------------------------------');
    console.log(`🔌 Initializing Database Connection...`);
    
    // 1. Try Atlas Cloud first if URI is provided
    if (ATLAS_URI) {
        try {
            console.log(`☁️ Attempting connection to MongoDB Atlas...`);
            // Check if URI contains default placeholder
            if (ATLAS_URI.includes('<password>')) {
                throw new Error("MONGODB_URI still contains '<password>' placeholder.");
            }
            await mongoose.connect(ATLAS_URI, { serverSelectionTimeoutMS: 5000 });
            console.log(`✅ SUCCESS: Connected to MongoDB Atlas (Cloud)`);
            return true;
        } catch (err) {
            console.warn(`⚠️ Cloud connection failed: ${err.message}`);
        }
    } else {
        console.log(`ℹ️ No Cloud MONGODB_URI detected in environment variables.`);
    }
    
    // 2. Try Local Fallback
    try {
        console.log(`🏠 Attempting fallback to Local MongoDB (${LOCAL_URI})...`);
        if (mongoose.connection.readyState !== 0) await mongoose.disconnect();
        await mongoose.connect(LOCAL_URI, { serverSelectionTimeoutMS: 3000 });
        console.log(`✅ SUCCESS: Connected to Local MongoDB`);
        return true;
    } catch (localErr) {
        console.error(`❌ CRITICAL: Local connection also failed: ${localErr.message}`);
        return false;
    }
};

// Initiate connection
connectWithFallback().then(success => {
    if (success) {
        console.log(`🚀 Smart LMS Data Engine is now ready.`);
    } else {
        console.log(`⚠️ Server is running in "No-DB" mode. Data persistence will be limited to browser LocalStorage.`);
    }
});

// --- Base Routes ---

app.get('/', (req, res) => {
    res.status(200).json({
        status: mongoose.connection.readyState === 1 ? "Connected" : "Running (Waiting for DB)",
        message: "Smart LMS API Server is active.",
        db_connected: mongoose.connection.readyState === 1
    });
});

app.get('/api/health', (req, res) => {
    res.status(200).json({ 
        status: "ok", 
        database: mongoose.connection.readyState === 1 ? "connected" : "disconnected",
        timestamp: new Date().toISOString()
    });
});

// --- API Routes ---

app.get('/api/init', async (req, res) => {
    try {
        if (mongoose.connection.readyState !== 1) {
            return res.json({ users: [], courses: [], progress: [], chats: [], db_pending: true });
        }
        
        const [users, courses, progress, chats] = await Promise.all([
            User.find(),
            Course.find(),
            Progress.find(),
            ChatSession.find()
        ]);
        res.json({ users, courses, progress, chats, db_pending: false });
    } catch (err) {
        console.error("Error in /api/init:", err);
        res.status(500).json({ error: err.message });
    }
});

app.post('/api/seed', async (req, res) => {
    try {
        if (mongoose.connection.readyState !== 1) throw new Error("Database not connected");
        
        console.log("🌱 Seeding database...");
        const { users, courses, progress } = req.body;
        
        await User.deleteMany({});
        await Course.deleteMany({});
        await Progress.deleteMany({});

        if (users && users.length > 0) await User.insertMany(users);
        if (courses && courses.length > 0) await Course.insertMany(courses);
        if (progress && progress.length > 0) await Progress.insertMany(progress);

        res.json({ success: true, message: "Seeding complete." });
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.get('/api/users', async (req, res) => {
    const users = await User.find();
    res.json(users);
});

app.post('/api/users', async (req, res) => {
    try {
        const newUser = new User(req.body);
        await newUser.save();
        res.json(newUser);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.put('/api/users/:id', async (req, res) => {
    try {
        const updated = await User.findOneAndUpdate({ id: req.params.id }, req.body, { new: true });
        res.json(updated);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.delete('/api/users/:id', async (req, res) => {
    try {
        await User.findOneAndDelete({ id: req.params.id });
        res.json({ success: true });
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.get('/api/courses', async (req, res) => {
    const courses = await Course.find();
    res.json(courses);
});

app.post('/api/courses', async (req, res) => {
    try {
        const newCourse = new Course(req.body);
        await newCourse.save();
        res.json(newCourse);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.put('/api/courses/:id', async (req, res) => {
    try {
        const updated = await Course.findOneAndUpdate({ id: req.params.id }, req.body, { new: true });
        res.json(updated);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.delete('/api/courses/:id', async (req, res) => {
    try {
        await Course.findOneAndDelete({ id: req.params.id });
        res.json({ success: true });
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.get('/api/progress', async (req, res) => {
    const progress = await Progress.find();
    res.json(progress);
});

app.post('/api/progress', async (req, res) => {
    try {
        const { userId, courseId } = req.body;
        const updated = await Progress.findOneAndUpdate(
            { userId, courseId }, 
            req.body, 
            { new: true, upsert: true }
        );
        res.json(updated);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.get('/api/chats', async (req, res) => {
    const chats = await ChatSession.find();
    res.json(chats);
});

app.post('/api/chats', async (req, res) => {
    try {
        const { id } = req.body;
        const updated = await ChatSession.findOneAndUpdate(
            { id }, 
            req.body, 
            { new: true, upsert: true }
        );
        res.json(updated);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`🚀 Server listening on http://localhost:${PORT}`);
});
