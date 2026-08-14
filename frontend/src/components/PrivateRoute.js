import React from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

// Wrap any page that should only be visible to logged-in users:
//   <Route path="/dashboard" element={<PrivateRoute><Dashboard /></PrivateRoute>} />
export default function PrivateRoute({ children }) {
  const { user, loading } = useAuth();

  if (loading) return <p className="centered">Loading...</p>;
  if (!user) return <Navigate to="/login" replace />;

  return children;
}
