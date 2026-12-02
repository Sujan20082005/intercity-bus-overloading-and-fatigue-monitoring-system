import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./theme.css";
function AuthorityDashboard() {

  const navigate = useNavigate();

  const [drivers, setDrivers] = useState([]);
  const [routeId, setRouteId] = useState("");

  useEffect(() => {

    const route = localStorage.getItem("route_id");

    if (!route) {
      navigate("/authority");
      return;
    }

    setRouteId(route);

    loadReport(route);

    const interval = setInterval(() => {
      loadReport(route);
    }, 3000);

    return () => clearInterval(interval);

  }, []);

  const loadReport = async (route) => {

    try {

      const res = await axios.get(
        `http://127.0.0.1:5000/authority-report/${route}`
      );

      setDrivers(res.data);

    } catch (err) {

      console.log(err);
    }
  };

  const logout = () => {

    localStorage.removeItem("authority_id");
    localStorage.removeItem("route_id");

    navigate("/authority");
  };

  const totalAlerts = drivers.reduce(
    (sum, driver) => sum + Number(driver.total_alerts),
    0
  );

  return (
    <div
style={{
  background: "linear-gradient(135deg,#0f172a,#1e293b,#111827)",
  padding: "20px",
  borderRadius: "15px",
  minWidth: "220px",
  transition: "0.3s",
  cursor: "pointer"
}}
onMouseEnter={(e) => {
  e.currentTarget.style.transform =
    "translateY(-5px)";
  e.currentTarget.style.boxShadow =
    "0px 0px 20px rgba(59,130,246,0.5)";
}}
onMouseLeave={(e) => {
  e.currentTarget.style.transform =
    "translateY(0px)";
  e.currentTarget.style.boxShadow =
    "none";
}}
    >

      <h1
  style={{
    fontSize: "48px",
    fontWeight: "700",
    marginBottom: "30px",
    background:
      "linear-gradient(90deg,#38bdf8,#60a5fa,#818cf8)",
    WebkitBackgroundClip: "text",
    WebkitTextFillColor: "transparent"
  }}
>
  Authority Dashboard
</h1>

      <div
        style={{
          display: "flex",
          gap: "20px",
          marginBottom: "30px",
          flexWrap: "wrap"
        }}
      >

        <div
          style={{
            background: "rgba(255,255,255,0.08)",
            backdropFilter: "blur(10px)",
            border: "1px solid rgba(255,255,255,0.15)",
            boxShadow: "0 8px 32px rgba(0,0,0,0.3)",
            padding: "20px",
            borderRadius: "15px",
            minWidth: "220px"
          }}
        >
          <h3>Route ID</h3>
          <h2>{routeId}</h2>
        </div>

        <div
          style={{
            background: "#1e293b",
            padding: "20px",
            borderRadius: "15px",
            minWidth: "220px"
          }}
        >
          <h3>Total Drivers</h3>
          <h2>{drivers.length}</h2>
        </div>

        <div
          style={{
            background: "#1e293b",
            padding: "20px",
            borderRadius: "15px",
            minWidth: "220px"
          }}
        >
          <h3>Total Alerts Today</h3>
          <h2 style={{ color: "red" }}>
            {totalAlerts}
          </h2>
        </div>

      </div>

     <table
  style={{
    width: "100%",
    borderCollapse: "collapse",
    background: "#1e293b",
    borderRadius: "10px",
    overflow: "hidden"
  }}
>
  <thead>
    <tr
      style={{
        background:
  "linear-gradient(90deg,#2563eb,#1d4ed8)",
        color: "white"
      }}
    >
      <th style={{ padding: "15px" }}>ID</th>
      <th style={{ padding: "15px" }}>Driver Name</th>
      <th style={{ padding: "15px" }}>Bus Number</th>
      <th style={{ padding: "15px" }}>Route</th>
      <th style={{ padding: "15px" }}>Total Alerts</th>
    </tr>
  </thead>

  <tbody>
    {drivers.map((driver) => (
      <tr
        key={driver.id}
        style={{
          textAlign: "center",
          transition: "0.3s",
          cursor: "pointer"
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.background =
            "#334155";
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.background =
            "#1e293b";
        }}
      >
        <td style={{ padding: "15px" }}>
          {driver.id}
        </td>

        <td style={{ padding: "15px" }}>
          {driver.name}
        </td>

        <td style={{ padding: "15px" }}>
          {driver.bus_number}
        </td>

        <td style={{ padding: "15px" }}>
          {driver.route_id}
        </td>

        <td
          style={{
            padding: "15px",
            fontWeight: "bold",
            color:
              driver.total_alerts > 0
                ? "#ff4d4d"
                : "#4ade80"
          }}
        >
          {driver.total_alerts}
        </td>
      </tr>
    ))}
  </tbody>
</table>

      <br />

      <button
        onClick={logout}
        style={{
          padding: "10px 20px",
          background: "red",
          color: "white",
          border: "none",
          borderRadius: "8px",
          cursor: "pointer"
        }}
      >
        Logout
      </button>

    </div>
  );
}

export default AuthorityDashboard;