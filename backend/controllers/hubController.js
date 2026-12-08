const Hub = require('../models/Hub');
const AppError = require('../utils/AppError');
const { cache, HUBS_CACHE_KEY } = require('../utils/cache');

/**
 * GET /api/v1/hubs
 * Return all hubs using node-cache with 60s TTL and X-Cache header.
 */
const getHubs = async (req, res, next) => {
  try {
    const cachedHubs = cache.get(HUBS_CACHE_KEY);
    if (cachedHubs) {
      res.set('X-Cache', 'HIT');
      return res.status(200).json({
        success: true,
        count: cachedHubs.length,
        hubs: cachedHubs,
      });
    }

    const hubs = await Hub.find().sort({ name: 1 }).lean();
    cache.set(HUBS_CACHE_KEY, hubs);
    res.set('X-Cache', 'MISS');

    return res.status(200).json({
      success: true,
      count: hubs.length,
      hubs,
    });
  } catch (err) {
    return next(err);
  }
};

/**
 * PATCH /api/v1/hubs/:id
 * Agent-only hub update; invalidates hubs:all cache entry.
 */
const updateHub = async (req, res, next) => {
  try {
    const allowedFields = ['name', 'city', 'pincode', 'isOperational'];
    const updates = {};

    allowedFields.forEach((field) => {
      if (req.body[field] !== undefined) {
        updates[field] = req.body[field];
      }
    });

    if (Object.keys(updates).length === 0) {
      return next(new AppError('No valid hub fields provided for update', 400));
    }

    const hub = await Hub.findByIdAndUpdate(req.params.id, updates, {
      new: true,
      runValidators: true,
    });

    if (!hub) {
      return next(new AppError('Hub not found', 404));
    }

    cache.del(HUBS_CACHE_KEY);

    return res.status(200).json({
      success: true,
      message: 'Hub updated successfully',
      hub,
    });
  } catch (err) {
    return next(err);
  }
};

module.exports = {
  getHubs,
  updateHub,
};
