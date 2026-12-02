
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./theme.css";

function AuthoritySignup() {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [authorityId, setAuthorityId] = useState("");
  const [routeId, setRouteId] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const signupAuthority = async () => {
    if (
      !username.trim() ||
      !authorityId.trim() ||
      !routeId.trim() ||
      !email.trim() ||
      !password ||
      !confirmPassword
    ) {
      alert("Please fill in all fields");
      return;
    }

    if (password !== confirmPassword) {
      alert("Passwords do not match");
      return;
    }

    try {
      await axios.post(
        "http://127.0.0.1:5000/authority-signup",
        {
          username: username.trim(),
          authority_id: authorityId.trim(),
          route_id: routeId.trim(),
          email: email.trim(),
          password
        }
      );

      alert("Authority Signup Successful!");
      navigate("/authority");

    } catch (err) {
      console.log("Signup Error:", err);

      alert(
        err.response?.data?.message ||
        "Signup Failed. Please try again."
      );
    }
  };

  return (
    <div className="container">
      <div className="login-card">

        <h1>Authority Signup</h1>

        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        <input
          type="text"
          placeholder="Authority ID"
          value={authorityId}
          onChange={(e) => setAuthorityId(e.target.value)}
        />

        <input
          type="text"
          placeholder="Route ID"
          value={routeId}
          onChange={(e) => setRouteId(e.target.value)}
        />

        <input
          type="email"
          placeholder="Email Address"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <input
          type="password"
          placeholder="Confirm Password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
        />

        <button onClick={signupAuthority}>
          Sign Up
        </button>

      </div>
    </div>
  );
}

export default AuthoritySignup;
