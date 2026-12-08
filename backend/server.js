require('dotenv').config();
const express = require('express');
const cors = require('cors');
const connectDB = require('./config/db');
const Customer = require('./models/Customer');
const Parcel = require('./models/Parcel');
const requestLogger = require('./middleware/requestLogger');
const { notFoundHandler, globalErrorHandler } = require('./middleware/errorHandler');
const registerNotificationListeners = require('./listeners/notificationListener');

const authRoutes = require('./routes/authRoutes');
const hubRoutes = require('./routes/hubRoutes');
const parcelRoutes = require('./routes/parcelRoutes');

const app = express();

// Middleware order: requestLogger -> cors/express.json -> routers -> 404 -> globalErrorHandler
app.use(requestLogger);
app.use(
  cors({
    origin: process.env.CLIENT_URL || '*',
    exposedHeaders: ['X-Cache'],
  })
);
app.use(express.json());

// API v1 routers
app.use('/api/v1/auth', authRoutes);
app.use('/api/v1/hubs', hubRoutes);
app.use('/api/v1/parcels', parcelRoutes);

// 404 and centralized error handlers (registered last)
app.use(notFoundHandler);
app.use(globalErrorHandler);

const PORT = process.env.PORT || 5000;

const startServer = async () => {
  try {
    await connectDB();
    await Promise.all([Customer.init(), Parcel.init()]);
    registerNotificationListeners();

    app.listen(PORT, () => {
      console.log(`SwiftParcel API server running on port ${PORT}`);
    });
  } catch (error) {
    console.error('Failed to start server:', error.message);
    process.exit(1);
  }
};

startServer();
