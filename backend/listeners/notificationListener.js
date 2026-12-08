const parcelEvents = require('../events/parcelEvents');

let registered = false;

/**
 * Register parcel notification event listeners once at server startup.
 */
const registerNotificationListeners = () => {
  if (registered) return;
  registered = true;

  parcelEvents.on('parcel-booked', (payload) => {
    try {
      const { trackingId, destinationCity, customerEmail } = payload || {};
      const startTime = new Date().toISOString();
      console.log(
        `[NOTIFY] start [${startTime}] Tracking: ${trackingId} | Destination: ${destinationCity} | Email: ${customerEmail}`
      );

      // Simulate asynchronous 2-second SMS notification dispatch after HTTP response
      setTimeout(() => {
        try {
          if (!trackingId) {
            throw new Error('Missing trackingId for notification dispatch');
          }
          const doneTime = new Date().toISOString();
          console.log(
            `[NOTIFY] done [${doneTime}] SMS notification sent for ${trackingId} to ${customerEmail}`
          );
        } catch (asyncErr) {
          console.error('[NOTIFY] error:', asyncErr.message);
        }
      }, 2000);
    } catch (err) {
      console.error('[NOTIFY] error:', err.message);
    }
  });
};

module.exports = registerNotificationListeners;
