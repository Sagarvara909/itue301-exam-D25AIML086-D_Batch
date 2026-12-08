import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

const STATUS_FLOW = ['booked', 'in-transit', 'out-for-delivery', 'delivered'];

const AgentPanel = () => {
  const { token, logout } = useAuth();
  const navigate = useNavigate();

  const [hubs, setHubs] = useState([]);
  const [parcels, setParcels] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  useEffect(() => {
    const loadAgentData = async () => {
      setLoading(true);
      setError('');
      try {
        const [hubsRes, parcelsRes] = await Promise.all([
          api.get('/hubs'),
          api.get('/parcels', {
            headers: { Authorization: `Bearer ${token}` },
          }),
        ]);
        setHubs(hubsRes.data.hubs || []);
        setParcels(parcelsRes.data.parcels || []);
      } catch (err) {
        if (err.response?.status === 401) {
          logout();
          navigate('/');
          return;
        }
        setError(err.response?.data?.message || 'Unable to load agent operations data.');
      } finally {
        setLoading(false);
      }
    };

    loadAgentData();
  }, [token, logout, navigate]);

  const handleToggleHub = async (hub) => {
    setNotice('');
    try {
      const res = await api.patch(
        `/hubs/${hub._id}`,
        { isOperational: !hub.isOperational },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );
      const updatedHub = res.data.hub;
      setHubs((prev) => prev.map((h) => (h._id === updatedHub._id ? updatedHub : h)));
      setNotice(
        `Hub "${updatedHub.name}" marked ${updatedHub.isOperational ? 'Operational' : 'Non-Operational'}.`
      );
    } catch (err) {
      if (err.response?.status === 401) {
        logout();
        navigate('/');
        return;
      }
      setError(err.response?.data?.message || 'Failed to update hub.');
    }
  };

  const getNextStatus = (currentStatus) => {
    const idx = STATUS_FLOW.indexOf(currentStatus);
    if (idx === -1 || idx >= STATUS_FLOW.length - 1) return null;
    return STATUS_FLOW[idx + 1];
  };

  const handleAdvanceStatus = async (parcel) => {
    const nextStatus = getNextStatus(parcel.status);
    if (!nextStatus) return;

    setNotice('');
    try {
      const res = await api.patch(
        `/parcels/${parcel._id}/status`,
        { status: nextStatus },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );
      const updatedParcel = res.data.parcel;
      setParcels((prev) =>
        prev.map((p) => (p._id === updatedParcel._id ? updatedParcel : p))
      );
      setNotice(`Parcel ${updatedParcel.trackingId} updated to "${updatedParcel.status}".`);
    } catch (err) {
      if (err.response?.status === 401) {
        logout();
        navigate('/');
        return;
      }
      setError(err.response?.data?.message || 'Failed to update parcel status.');
    }
  };

  return (
    <div className="page-container">
      <div className="section-header">
        <div>
          <h1 className="page-title">Agent Operations Panel</h1>
          <p className="page-subtitle">Manage hub availability and advance parcel delivery stages</p>
        </div>
      </div>

      {notice && <div className="alert alert-success">{notice}</div>}
      {error && <div className="alert alert-error">{error}</div>}
      {loading && <div className="status-banner">Loading agent dashboard...</div>}

      {!loading && (
        <div className="agent-sections">
          <section className="card">
            <h2 className="section-title">Dispatch Hubs</h2>
            <div className="table-responsive">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Hub Name</th>
                    <th>City</th>
                    <th>Pincode</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {hubs.map((hub) => (
                    <tr key={hub._id}>
                      <td>{hub.name}</td>
                      <td>{hub.city}</td>
                      <td>{hub.pincode}</td>
                      <td>
                        <span className={`badge ${hub.isOperational ? 'badge-green' : 'badge-red'}`}>
                          {hub.isOperational ? 'Operational' : 'Non-Operational'}
                        </span>
                      </td>
                      <td>
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => handleToggleHub(hub)}
                        >
                          {hub.isOperational ? 'Disable Hub' : 'Enable Hub'}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="card">
            <h2 className="section-title">Parcel Shipments</h2>
            {parcels.length === 0 ? (
              <p className="empty-text">No parcels found in the system.</p>
            ) : (
              <div className="table-responsive">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Tracking ID</th>
                      <th>Customer</th>
                      <th>Origin Hub</th>
                      <th>Destination</th>
                      <th>Service</th>
                      <th>Weight</th>
                      <th>Charge</th>
                      <th>Status</th>
                      <th>Progression</th>
                    </tr>
                  </thead>
                  <tbody>
                    {parcels.map((parcel) => {
                      const nextStatus = getNextStatus(parcel.status);
                      return (
                        <tr key={parcel._id}>
                          <td>
                            <strong>{parcel.trackingId}</strong>
                          </td>
                          <td>{parcel.customerId?.name || 'Customer'}</td>
                          <td>{parcel.originHubId?.name || '—'}</td>
                          <td>{parcel.destinationCity}</td>
                          <td className="capitalize">{parcel.serviceType}</td>
                          <td>{parcel.weightKg} kg</td>
                          <td>₹{parcel.charge}</td>
                          <td>{parcel.status}</td>
                          <td>
                            {nextStatus ? (
                              <button
                                type="button"
                                className="btn btn-primary btn-sm"
                                onClick={() => handleAdvanceStatus(parcel)}
                              >
                                Mark {nextStatus}
                              </button>
                            ) : (
                              <span className="muted-text">Finalized</span>
                            )}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
};

export default AgentPanel;
