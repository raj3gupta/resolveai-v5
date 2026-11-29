const mongoose = require('mongoose');

const artworkSchema = new mongoose.Schema({
    title: {
        type: String,
        default: 'Untitled Creation'
    },
    contentImage: {
        type: String,
        required: true
    },
    styleImage: {
        type: String,
        required: true
    },
    resultImage: {
        type: String,
        required: true
    },
    alpha: {
        type: Number,
        default: 1.0
    },
    user: {
        type: mongoose.Schema.Types.ObjectId,
        ref: 'User',
        default: null
    },
    userName: {
        type: String,
        default: 'Anonymous'
    },
    createdAt: {
        type: Date,
        default: Date.now
    }
});

const artworkModel = mongoose.model('Artwork', artworkSchema);

module.exports = artworkModel;
