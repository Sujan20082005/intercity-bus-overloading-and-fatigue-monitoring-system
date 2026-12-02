import { useEffect, useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import "./ddash.css";

function DriverDashboard() {
  const [events, setEvents] = useState([]);
  const [status, setStatus] = useState("SAFE");
  const [ear, setEar] = useState(0);
  const navigate = useNavigate();

  const driverId = localStorage.getItem("driver_id");
  const driverName = localStorage.getItem("driver_name");
  const busNumber = localStorage.getItem("bus_number");
  const routeId = localStorage.getItem("route_id");

  useEffect(() => {
    loadEvents();

    const interval = setInterval(() => {
      loadEvents();
      loadStatus();
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const loadEvents = async () => {
    try {
      const res = await axios.get(
        `http://127.0.0.1:5000/driver-events/${driverId}`
      );

      setEvents(res.data);
    } catch (err) {
      console.log(err);
    }
  };

  const loadStatus = async () => {
    try {
      const res = await axios.get(
        "http://127.0.0.1:5000/live-status"
      );

      setStatus(res.data.status);
      setEar(res.data.ear);
    } catch (err) {
      console.log(err);
    }
  };

  const startMonitoring = async () => {
    await axios.get(
      "http://127.0.0.1:5000/start-monitoring"
    );

    alert("Monitoring Started");
  };

  const stopMonitoring = async () => {
    await axios.get(
      "http://127.0.0.1:5000/stop-monitoring"
    );

    alert("Monitoring Stopped");
  };
  const logout = () => {
  localStorage.removeItem("driver_id");
  navigate("/driver");
};

  return (
    <div className="driver-dashboard">

      <h1>Driver Dashboard</h1>

      <h2>Welcome {driverName}</h2>

      <h3>Bus Number: {busNumber}</h3>

      <h3>Route: {routeId}</h3>

      <h3>Camera Status: READY</h3>

      <div>
        <div className="action-buttons">
          <button className="fab start-btn" onClick={startMonitoring}>
            ▶
            <span>Start Monitoring</span>
          </button>

          <button className="fab stop-btn" onClick={stopMonitoring}>
            ■
            <span>Stop Monitoring</span>
          </button>
        </div>
      </div>

      <h3>EAR Value: {Number(ear).toFixed(3)}</h3>

      <h2 data-status={status}>Status: {status}</h2>

      <div className="card">
        <h3>Total Drowsy Alerts</h3>
        <h1>{events.length}</h1>
      </div>

      <h2>Recent Drowsy Events</h2>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Time</th>
            <th>Status</th>
          </tr>
        </thead>

        <tbody>
          {events.map((e) => (
            <tr key={e.id}>
              <td>{e.id}</td>
              <td>{e.event_time}</td>
              <td data-status={e.status}>{e.status}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <button onClick={logout}>Logout</button>

    </div>
  );
}

export default DriverDashboard;