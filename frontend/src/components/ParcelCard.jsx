const STATUS_COLOR_MAP = {
  booked: { backgroundColor: '#dbeafe', color: '#1d4ed8', borderColor: '#93c5fd' },
  'in-transit': { backgroundColor: '#ffedd5', color: '#c2410c', borderColor: '#fdba74' },
  'out-for-delivery': { backgroundColor: '#f3e8ff', color: '#7e22ce', borderColor: '#d8b4fe' },
  delivered: { backgroundColor: '#dcfce7', color: '#15803d', borderColor: '#86efac' },
  cancelled: { backgroundColor: '#f3f4f6', color: '#4b5563', borderColor: '#d1d5db' },
};

const ParcelCard = ({
  trackingId,
  destinationCity,
  weightKg,
  serviceType,
  status,
  charge,
  onCancel,
}) => {
  const pillStyle = STATUS_COLOR_MAP[status] || STATUS_COLOR_MAP.cancelled;

  return (
    <div className="parcel-card">
      <div className="parcel-card-header">
        <div>
          <span className="parcel-tracking-label">Tracking ID</span>
          <h3 className="parcel-tracking-id">{trackingId}</h3>
        </div>
        <div className="parcel-badges">
          {serviceType === 'express' && <span className="express-tag">EXPRESS</span>}
          <span className="status-pill" style={pillStyle}>
            {status}
          </span>
        </div>
      </div>

      <div className="parcel-details-grid">
        <div className="parcel-detail-item">
          <span className="detail-label">Destination City</span>
          <span className="detail-value">{destinationCity}</span>
        </div>
        <div className="parcel-detail-item">
          <span className="detail-label">Weight</span>
          <span className="detail-value">{weightKg} kg</span>
        </div>
        <div className="parcel-detail-item">
          <span className="detail-label">Service Type</span>
          <span className="detail-value capitalize">{serviceType}</span>
        </div>
        <div className="parcel-detail-item">
          <span className="detail-label">Charge</span>
          <span className="detail-value">₹{charge}</span>
        </div>
      </div>

      {status === 'booked' && (
        <div className="parcel-card-actions">
          <button
            type="button"
            className="btn btn-danger"
            onClick={() => onCancel(trackingId)}
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  );
};

export default ParcelCard;
