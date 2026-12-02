
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./theme.css";

function DriverLogin() {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const loginDriver = async () => {
    if (!username.trim() || !password) {
      alert("Please enter both username and password.");
      return;
    }

    setLoading(true);

    try {
      const res = await axios.post(
        "http://127.0.0.1:5000/driver-login",
        {
          username: username.trim(),
          password: password
        },
        {
          headers: {
            "Content-Type": "application/json"
          },
          timeout: 10000
        }
      );

      console.log("Driver Login Response:", res.data);

      if (res.data.success) {
        localStorage.setItem("driver_id", res.data.driver_id);
        localStorage.setItem("driver_name", res.data.name);
        localStorage.setItem("bus_number", res.data.bus_number);
        localStorage.setItem("route_id", res.data.route_id);

        alert("Driver Login Successful!");

        navigate("/driver-dashboard");
      } else {
        alert(res.data.message || "Invalid Username or Password");
      }

    } catch (err) {
      console.error("Driver Login Error:", err);

      if (err.response) {
        console.error("Server Response:", err.response.data);

        alert(
          err.response.data.message ||
          `Login failed. Server error: ${err.response.status}`
        );

      } else if (err.request) {
        alert(
          "Cannot connect to backend. Check whether Flask is running on port 5000."
        );

      } else {
        alert("Request Error: " + err.message);
      }

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="login-card">

        <h1>Driver Login</h1>

        <button
          type="button"
          onClick={() => navigate("/driver-signup")}
        >
          Sign Up
        </button>

        <br /><br />

        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          autoComplete="username"
        />

        <br /><br />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete="current-password"
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              loginDriver();
            }
          }}
        />

        <br /><br />

        <button
          type="button"
          onClick={loginDriver}
          disabled={loading}
        >
          {loading ? "Logging in..." : "Login"}
        </button>

      </div>
    </div>
  );
}

export default DriverLogin;
