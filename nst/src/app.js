const express = require('express');
const cors = require('cors');
const cookieParser = require('cookie-parser');

const authRoutes = require('./routes/auth.routes');
const artworkRoutes = require('./routes/artwork.routes');
const { uploadsDir } = require('./middlewares/upload.middleware');

const app = express();

// Global Middleware
app.use(cors({
    origin: ['http://localhost:5173', 'http://127.0.0.1:5173'],
    credentials: true
}));
app.use(express.json());
app.use(cookieParser());


app.use('/uploads', express.static(uploadsDir));


app.use('/api/auth', authRoutes);
app.use('/api', artworkRoutes);

module.exports = app;
