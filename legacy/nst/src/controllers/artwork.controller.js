const artworkModel = require('../models/artwork.model');
const { transferStyle, AI_SERVICE_URL } = require('../services/ai.service');
const mongoose = require('mongoose');

async function generateArtwork(req, res) {
    const requestId = require("node:crypto").randomUUID();
    res.set("X-Request-ID", requestId);
    try {
        if (!req.files || !req.files.content || !req.files.style) {
            return res.status(400).json({ error: 'Both content and style images are required.' });
        }

        const contentFile = req.files.content[0];
        const styleFile = req.files.style[0];
        const alpha = parseFloat(req.body.alpha ?? 1.0);
        const title = req.body.title || 'Untitled Creation';


        const userId = req.user.id;
        const userName = req.user.name || req.user.username || 'Studio Artist';


        const { resultImageUrl } = await transferStyle({
            requestId,
            contentFilePath: contentFile.path,
            styleFilePath: styleFile.path,
            contentFilename: contentFile.originalname,
            styleFilename: styleFile.originalname,
            alpha
        });

        const contentImageUrl = `/uploads/${contentFile.filename}`;
        const styleImageUrl = `/uploads/${styleFile.filename}`;

        const savedArtwork = await artworkModel.create({
            title,
            contentImage: contentImageUrl,
            styleImage: styleImageUrl,
            resultImage: resultImageUrl,
            alpha,
            user: userId,
            userName
        });

        return res.status(201).json({
            success: true,
            message: 'Artwork generated successfully',
            artwork: savedArtwork
        });
    } catch (error) {
        console.error('[Artwork Controller - Generate Error]:', error, requestId);
        return res.status(500).json({ error: error.message || 'Style transfer processing failed.' });
    }
}

async function getAllArtworks(req, res) {
    try {
        const userId = req.user.id;
        const artworks = await artworkModel.find({ user: userId }).sort({ createdAt: -1 });
        return res.status(200).json(artworks);
    } catch (error) {
        console.error('[Artwork Controller - GetAll Error]:', error);
        return res.status(500).json({ error: error.message });
    }
}

async function deleteArtwork(req, res) {
    try {
        const { id } = req.params;
        const userId = req.user.id;

        const deleted = await artworkModel.findOneAndDelete({ _id: id, user: userId });
        if (!deleted) {
            return res.status(404).json({ message: 'Artwork not found or unauthorized.' });
        }
        return res.status(200).json({ success: true, deleted });
    } catch (error) {
        console.error('[Artwork Controller - Delete Error]:', error);
        return res.status(500).json({ error: error.message });
    }
}

async function getHealth(req, res) {
    return res.status(200).json({
        status: 'ok',
        mongoConnected: mongoose.connection.readyState === 1,
        aiServiceUrl: AI_SERVICE_URL
    });
}

module.exports = {
    generateArtwork,
    getAllArtworks,
    deleteArtwork,
    getHealth
};
