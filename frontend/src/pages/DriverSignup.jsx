import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./theme.css";

function DriverSignup() {

  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [username, setUsername] = useState("");
  const [busNumber, setBusNumber] = useState("");
  const [routeId, setRouteId] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] =
    useState("");

  const signup = async () => {

    if (password !== confirmPassword) {
      alert("Passwords do not match");
      return;
    }

    try {

      await axios.post(
        "http://127.0.0.1:5000/driver-signup",
        {
          name,
          username,
          password,
          bus_number: busNumber,
          route_id: routeId
        }
      );

      alert("Signup Successful");

      navigate("/driver");

    } catch (err) {

      console.log(err);
      alert("Signup Failed");
    }
  };

  return (
    <div className="container">
      <div className="login-card">

        <h1>Driver Signup</h1>

        <input
          placeholder="Driver Name"
          value={name}
          onChange={(e) =>
            setName(e.target.value)
          }
        />
        <br /><br />

        <input
          placeholder="Username"
          value={username}
          onChange={(e) =>
            setUsername(e.target.value)
          }
        />
        <br /><br />

        <input
          placeholder="Bus Number"
          value={busNumber}
          onChange={(e) =>
            setBusNumber(e.target.value)
          }
        />
        <br /><br />

        <input
          placeholder="Route ID"
          value={routeId}
          onChange={(e) =>
            setRouteId(e.target.value)
          }
        />
        <br /><br />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) =>
            setPassword(e.target.value)
          }
        />
        <br /><br />

        <input
          type="password"
          placeholder="Confirm Password"
          value={confirmPassword}
          onChange={(e) =>
            setConfirmPassword(e.target.value)
          }
        />
        <br /><br />

        <button onClick={signup}>
          Sign Up
        </button>

      </div>
    </div>
  );
}

export default DriverSignup;