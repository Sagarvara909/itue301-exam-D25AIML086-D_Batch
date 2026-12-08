const ALLOWED_SERVICE_TYPES = ['standard', 'express'];

/**
 * Validate POST /api/v1/parcels request body before any database call.
 */
const validateParcel = (req, res, next) => {
  const { destinationCity, weightKg, serviceType } = req.body;

  if (typeof destinationCity !== 'string' || destinationCity.trim().length === 0) {
    return res.status(400).json({
      success: false,
      message: 'Validation error: destinationCity must be a non-empty string',
    });
  }

  if (typeof weightKg !== 'number' || !Number.isFinite(weightKg)) {
    return res.status(400).json({
      success: false,
      message: 'Validation error: weightKg must be a valid number',
    });
  }

  if (!ALLOWED_SERVICE_TYPES.includes(serviceType)) {
    return res.status(400).json({
      success: false,
      message: 'Validation error: serviceType must be standard or express',
    });
  }

  return next();
};

module.exports = validateParcel;
