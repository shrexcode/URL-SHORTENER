import React, { createContext, useContext, useEffect, useState } from "react";
import { api } from "./api";

// React Context lets every component know whether someone is logged in,
// without having to pass that information down through every component.
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // On first load, if there's a saved token, try to fetch the user's
  // profile so a page refresh doesn't log you out.
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .me()
      .then(setUser)
      .catch(() => localStorage.removeItem("token"))
      .finally(() => setLoading(false));
  }, []);

  async function login(username, password) {
    const { access_token } = await api.login(username, password);
    localStorage.setItem("token", access_token);
    const profile = await api.me();
    setUser(profile);
  }

  async function register(username, email, password) {
    await api.register(username, email, password);
    await login(username, password);
  }

  function logout() {
    localStorage.removeItem("token");
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
