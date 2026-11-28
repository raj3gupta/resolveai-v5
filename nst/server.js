// Launch a local copy of NST's Express app with read-only diagnostics.
const mongoose = require('mongoose');
const app = require('./src/app');
const logs = [];
const originalLog = console.log;
const originalError = console.error;

function record(level, args) {
    const message = args.map(String).join(' ')
        .replace(/mongodb(?:\+srv)?:\/\/\S+/g, '[MongoDB URI redacted]');
    logs.push({time: new Date().toISOString(), level, message});
    if (logs.length > 20) logs.shift();
}
console.log = (...args) => { record('INFO', args); originalLog(...args); };
console.error = (...args) => { record('ERROR', args); originalError(...args); };

app.get('/health', (req, res) => res.json({status: 'alive', service: 'nst-backend'}));
app.get('/diagnostics/logs', (req, res) => res.json({entries: logs}));
app.get('/diagnostics/database', async (req, res) => {
    if (mongoose.connection.readyState !== 1) {
        return res.json({reachable: false, error: 'MongoDB connection is not established'});
    }
    try {
        await mongoose.connection.db.admin().ping({maxTimeMS: 1000});
        res.json({reachable: true, check: 'MongoDB ping succeeded'});
    } catch (error) {
        console.error('MongoDB ping failed', error.name);
        res.json({reachable: false, error: error.name});
    }
});
// This read-only test route exercises Express exception handling.
app.get('/api/status', (req, res) => {
    const details = process.env.RESOLVEAI_SCENARIO === 'api-error' ? undefined : {status: 'ok'};
    res.json({status: details.status});
});
app.use((error, req, res, next) => {
    console.error(req.method, req.path, error.name, error.message);
    res.status(500).json({error: 'Internal server error'});
});
const uri = process.env.MONGODB_URI || 'mongodb://127.0.0.1:27017/resolveai_nst';
mongoose.connect(uri, {serverSelectionTimeoutMS: 2000})
    .then(() => console.log('MongoDB connected'))
    .catch(error => console.error('MongoDB connection failed', error.name));
app.listen(5002, '127.0.0.1', () => console.log('NST backend listening on port 5002'));
