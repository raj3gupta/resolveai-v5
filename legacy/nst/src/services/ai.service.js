const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');
const path = require('path');
const { uploadsDir } = require('../middlewares/upload.middleware');

const AI_SERVICE_URL = process.env.AI_SERVICE_URL || 'http://localhost:8000';

/**
 * Sends content and style images to the Python FastAPI microservice
 * and saves the generated stylized image to the uploads folder.
 */
async function transferStyle({ requestId, contentFilePath, styleFilePath, contentFilename, styleFilename, alpha = 1.0 }) {
    console.log(`[AI Service] Forwarding request to Python NST Engine at ${AI_SERVICE_URL} (alpha=${alpha})...`);

    const formData = new FormData();
    formData.append('content', fs.createReadStream(contentFilePath), contentFilename || 'content.jpg');
    formData.append('style', fs.createReadStream(styleFilePath), styleFilename || 'style.jpg');
    formData.append('alpha', alpha.toString());

    const response = await axios.post(`${AI_SERVICE_URL}/api/stylize`, formData, {
        headers: {
            ...formData.getHeaders(),
            'X-Request-ID': requestId
        },
        responseType: 'arraybuffer',
        timeout: 60000
    }).catch(error => {
        if (error.response) console.error(requestId, 'upstream HTTP', error.response.status);
        throw error;
    });

    // Save generated image to disk
    const resultFilename = `stylized-${Date.now()}-${Math.round(Math.random() * 1e9)}.jpg`;
    const resultFilePath = path.join(uploadsDir, resultFilename);
    fs.writeFileSync(resultFilePath, Buffer.from(response.data));

    console.log(`[AI Service] Successfully saved generated artwork: ${resultFilename}`);

    return {
        resultFilename,
        resultImageUrl: `/uploads/${resultFilename}`
    };
}

module.exports = {
    transferStyle,
    AI_SERVICE_URL
};
