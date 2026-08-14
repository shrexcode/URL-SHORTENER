import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="navbar">
      <Link to="/" className="brand">
        🔗 URL Shortener
      </Link>
      <div className="nav-links">
        {user ? (
          <>
            <span className="nav-user">Hi, {user.username}</span>
            <Link to="/dashboard">Dashboard</Link>
            <button onClick={handleLogout} className="link-button">
              Log out
            </button>
          </>
        ) : (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/register">Sign up</Link>
          </>
        )}
      </div>
    </nav>
  );
}
