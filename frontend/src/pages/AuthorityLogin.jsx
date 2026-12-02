
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./theme.css";

function AuthorityLogin() {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const loginAuthority = async () => {
    // Validate input
    if (!username.trim() || !password) {
      alert("Please enter both username and password.");
      return;
    }

    setLoading(true);

    try {
      const res = await axios.post(
        "http://127.0.0.1:5000/authority-login",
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

      console.log("Authority Login Response:", res.data);

      if (res.data.success) {
        localStorage.setItem(
          "authority_id",
          res.data.authority_id
        );

        localStorage.setItem(
          "route_id",
          res.data.route_id
        );

        alert("Authority Login Successful!");

        navigate("/authority-dashboard");
      } else {
        alert(
          res.data.message || "Invalid Username or Password"
        );
      }

    } catch (err) {
      console.error("Authority Login Error:", err);

      if (err.response) {
        // Backend responded with an error
        console.error("Server Response:", err.response.data);

        alert(
          err.response.data.message ||
          `Login failed. Server error: ${err.response.status}`
        );

      } else if (err.request) {
        // Request was sent but no response received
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

        <h1>Authority Login</h1>

        <button
          type="button"
          onClick={() => navigate("/authority-signup")}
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
              loginAuthority();
            }
          }}
        />

        <br /><br />

        <button
          type="button"
          onClick={loginAuthority}
          disabled={loading}
        >
          {loading ? "Logging in..." : "Login"}
        </button>

      </div>
    </div>
  );
}

export default AuthorityLogin;
