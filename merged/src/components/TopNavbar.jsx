import React from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const TopNavbar = ({ title }) => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="top-navbar">
      <h1 className="page-title">{title}</h1>

      <div
        className="navbar-actions"
        style={{
          display: "flex",
          alignItems: "center",
          gap: "16px",
        }}
      >
        <div
          style={{
            textAlign: "right",
            fontSize: "14px",
          }}
        >
          <div>
            <strong>{user?.full_name}</strong>
          </div>
          <div
            style={{
              color: "#666",
              fontSize: "12px",
            }}
          >
            {user?.email}
          </div>
        </div>

        <button
          onClick={handleLogout}
          style={{
            background: "#ef4444",
            color: "#fff",
            border: "none",
            padding: "8px 16px",
            borderRadius: "6px",
            cursor: "pointer",
            fontWeight: "600",
          }}
        >
          Logout
        </button>
      </div>
    </header>
  );
};

export default TopNavbar;