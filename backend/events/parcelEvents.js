const EventEmitter = require('events');

/**
 * Shared EventEmitter instance for asynchronous parcel domain events.
 */
class ParcelEventEmitter extends EventEmitter {}

const parcelEvents = new ParcelEventEmitter();

module.exports = parcelEvents;
