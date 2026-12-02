import { BrowserRouter, Routes, Route } from "react-router-dom";

import Home from "./pages/Home";
import DriverLogin from "./pages/DriverLogin";
import DriverSignup from "./pages/DriverSignup";
import DriverDashboard from "./pages/DriverDashboard";
import AuthorityLogin from "./pages/AuthorityLogin";
import AuthoritySignup from "./pages/AuthoritySignup";
import AuthorityDashboard from "./pages/AuthorityDashboard";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />

        <Route path="/driver" element={<DriverLogin />} />
        <Route path="/driver-signup" element={<DriverSignup />} />
        <Route path="/driver-dashboard" element={<DriverDashboard />} />

        <Route path="/authority" element={<AuthorityLogin />} />
        <Route path="/authority-signup" element={<AuthoritySignup />} />
        <Route
          path="/authority-dashboard"
          element={<AuthorityDashboard />}
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;