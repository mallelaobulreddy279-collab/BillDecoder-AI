import { Routes, Route, Link, Navigate, useNavigate } from "react-router-dom";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import DashboardPage from "./pages/DashboardPage";
import UploadBillPage from "./pages/UploadBillPage";
import AnalysisPage from "./pages/AnalysisPage";
import HistoryPage from "./pages/HistoryPage";
import { api } from "./services/api";

const Private = ({ children }) => (sessionStorage.getItem("token") ? children : <Navigate to="/login" />);

export default function App() {
  const go = useNavigate();
  const inside = sessionStorage.getItem("token");
  async function logout() {
    await api("/logout", { method: "POST" }).catch(() => {});
    sessionStorage.removeItem("token");
    go("/");
  }
  return (
    <div className="mx-auto max-w-5xl p-5">
      <nav className="card flex flex-wrap items-center gap-4">
        <Link to="/" className="mr-auto text-lg font-bold">BillDecoder AI</Link>
        {inside ? (<>
          <Link to="/dashboard">Dashboard</Link><Link to="/upload">Upload</Link><Link to="/history">History</Link>
          <button onClick={logout}>Log out</button>
        </>) : (<><Link to="/login">Log in</Link><Link to="/register" className="btn">Get started</Link></>)}
      </nav>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/dashboard" element={<Private><DashboardPage /></Private>} />
        <Route path="/upload" element={<Private><UploadBillPage /></Private>} />
        <Route path="/bills/:id" element={<Private><AnalysisPage /></Private>} />
        <Route path="/history" element={<Private><HistoryPage /></Private>} />
        <Route path="*" element={<p className="py-10">Page not found.</p>} />
      </Routes>
    </div>
  );
}
