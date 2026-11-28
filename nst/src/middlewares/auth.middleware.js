const jwt = require('jsonwebtoken');

const JWT_SECRET = process.env.JWT_SECRET || 'nst_super_secret_jwt_key_2026';

function getToken(req) {

    if (req.cookies && req.cookies.token) {
        return req.cookies.token;
    }
    return null;
}

// Required authentication middleware - cookie-only
async function authUser(req, res, next) {
    const token = getToken(req);

    if (!token) {
        return res.status(401).json({ message: 'Unauthorized. Authentication cookie not found. Please log in.' });
    }

    try {
        const decoded = jwt.verify(token, JWT_SECRET);
        req.user = decoded;
        next();
    } catch (err) {
        return res.status(401).json({ message: 'Invalid or expired session cookie. Please log in again.' });
    }
}

module.exports = {
    authUser,
    JWT_SECRET
};
