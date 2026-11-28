const express = require('express');
const artworkController = require('../controllers/artwork.controller');
const { authUser } = require('../middlewares/auth.middleware');
const { upload } = require('../middlewares/upload.middleware');

const router = express.Router();

// Generate new stylized artwork (strictly authenticated)
router.post(
    '/generate',
    authUser,
    upload.fields([
        { name: 'content', maxCount: 1 },
        { name: 'style', maxCount: 1 }
    ]),
    artworkController.generateArtwork
);

// Get user's private studio artworks (strictly authenticated)
router.get('/artworks', authUser, artworkController.getAllArtworks);

// Delete an artwork (strictly authenticated)
router.delete('/artworks/:id', authUser, artworkController.deleteArtwork);

// Health check endpoint (public)
router.get('/health', artworkController.getHealth);

module.exports = router;
