import express from 'express';
import dotenv from 'dotenv';
dotenv.config();
import cors from 'cors';
import ConnectDB from './config/ConnectDB.js';
import User from './models/UserModel.js';

const app = express();
app.use(cors());
app.use(express.json());

// Connect to MongoDB
ConnectDB();

// Sync Clerk User
app.post('/api/users', async (req, res) => {
    const { clerkid } = req.body;

    if (!clerkid) {
        return res.status(400).json({ success: false, error: 'clerkid is required' });
    }

    try {
        const user = await User.findOneAndUpdate(
            { clerkid },
            { clerkid },
            { upsert: true, returnDocument: 'after', runValidators: true }
        );

        res.status(200).json({
            success: true,
            message: 'User synced successfully',
            user,
        });
    } catch (error) {
        console.error('Error syncing user:', error);
        res.status(500).json({ success: false, error: 'Database synchronization failed' });
    }
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});

export default app;