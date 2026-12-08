const Parcel = require('../models/Parcel');
const Hub = require('../models/Hub');
const Customer = require('../models/Customer');
const AppError = require('../utils/AppError');
const parcelEvents = require('../events/parcelEvents');

const STATUS_FLOW = ['booked', 'in-transit', 'out-for-delivery', 'delivered'];

const calculateCharge = (weightKg, serviceType) => {
  const baseCharge = 50 + 20 * weightKg;
  const total = serviceType === 'express' ? baseCharge * 1.5 : baseCharge;
  return Math.round(total);
};

const generateTrackingId = () => {
  const randomDigits = Math.floor(1000 + Math.random() * 9000);
  return `SP${Date.now()}${randomDigits}`;
};

/**
 * POST /api/v1/parcels
 * Book a parcel after verifying operational origin hub and calculating charge on server.
 */
const createParcel = async (req, res, next) => {
  try {
    const { originHubId, destinationCity, weightKg, serviceType } = req.body;

    if (!originHubId) {
      return next(new AppError('originHubId is required', 400));
    }

    const originHub = await Hub.findById(originHubId);
    if (!originHub) {
      return next(new AppError('Origin hub not found', 400));
    }

    if (!originHub.isOperational) {
      return next(new AppError('Selected origin hub is currently not operational', 400));
    }

    // Compute charge independently on backend; ignore any client-submitted charge
    const charge = calculateCharge(weightKg, serviceType);
    const trackingId = generateTrackingId();

    const parcel = await Parcel.create({
      trackingId,
      customerId: req.user.id,
      originHubId: originHub._id,
      destinationCity: destinationCity.trim(),
      weightKg,
      serviceType,
      charge,
      status: 'booked',
    });

    const customer = await Customer.findById(req.user.id).select('email').lean();

    try {
      parcelEvents.emit('parcel-booked', {
        trackingId: parcel.trackingId,
        destinationCity: parcel.destinationCity,
        customerEmail: customer ? customer.email : '',
      });
    } catch (emitErr) {
      console.error('Event emit error:', emitErr.message);
    }

    return res.status(201).json({
      success: true,
      message: 'Parcel booked successfully',
      trackingId: parcel.trackingId,
      parcel,
    });
  } catch (err) {
    return next(err);
  }
};

/**
 * GET /api/v1/parcels/my
 * Fetch authenticated customer's parcels sorted newest first with populated origin hub.
 */
const getMyParcels = async (req, res, next) => {
  try {
    const parcels = await Parcel.find({ customerId: req.user.id })
      .populate('originHubId', 'name city')
      .sort({ createdAt: -1 });

    return res.status(200).json({
      success: true,
      count: parcels.length,
      parcels,
    });
  } catch (err) {
    return next(err);
  }
};

/**
 * GET /api/v1/parcels
 * Agent-only listing of all parcels for status management in AgentPanel.
 */
const getAllParcels = async (req, res, next) => {
  try {
    const parcels = await Parcel.find()
      .populate('originHubId', 'name city')
      .populate('customerId', 'name email')
      .sort({ createdAt: -1 });

    return res.status(200).json({
      success: true,
      count: parcels.length,
      parcels,
    });
  } catch (err) {
    return next(err);
  }
};

/**
 * PATCH /api/v1/parcels/:id/cancel
 * Allow only the parcel owner to cancel a parcel while status is "booked".
 */
const cancelParcel = async (req, res, next) => {
  try {
    const parcel = await Parcel.findById(req.params.id);

    if (!parcel) {
      return next(new AppError('Parcel not found', 404));
    }

    if (parcel.customerId.toString() !== req.user.id) {
      return next(new AppError('Forbidden: only the parcel owner can cancel this parcel', 403));
    }

    if (parcel.status !== 'booked') {
      return next(
        new AppError(`Cannot cancel parcel with status "${parcel.status}". Only booked parcels can be cancelled`, 400)
      );
    }

    parcel.status = 'cancelled';
    await parcel.save();

    await parcel.populate('originHubId', 'name city');

    return res.status(200).json({
      success: true,
      message: 'Parcel cancelled successfully',
      parcel,
    });
  } catch (err) {
    return next(err);
  }
};

/**
 * PATCH /api/v1/parcels/:id/status
 * Agent-only status progression strictly enforcing the sequential flow array.
 */
const updateParcelStatus = async (req, res, next) => {
  try {
    const { status } = req.body;
    const parcel = await Parcel.findById(req.params.id);

    if (!parcel) {
      return next(new AppError('Parcel not found', 404));
    }

    const currentIndex = STATUS_FLOW.indexOf(parcel.status);
    const newIndex = STATUS_FLOW.indexOf(status);

    if (currentIndex === -1) {
      return next(
        new AppError(`Parcel in status "${parcel.status}" cannot be progressed further`, 400)
      );
    }

    if (newIndex === -1 || newIndex !== currentIndex + 1) {
      const expectedNext = STATUS_FLOW[currentIndex + 1];
      return next(
        new AppError(
          expectedNext
            ? `Invalid status transition from "${parcel.status}" to "${status}". Next allowed status is "${expectedNext}"`
            : `Parcel is already at final status "${parcel.status}"`,
          400
        )
      );
    }

    parcel.status = status;
    await parcel.save();

    await parcel.populate('originHubId', 'name city');
    await parcel.populate('customerId', 'name email');

    return res.status(200).json({
      success: true,
      message: 'Parcel status updated successfully',
      parcel,
    });
  } catch (err) {
    return next(err);
  }
};

module.exports = {
  createParcel,
  getMyParcels,
  getAllParcels,
  cancelParcel,
  updateParcelStatus,
};
