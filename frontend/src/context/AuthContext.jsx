import { createContext, useContext, useEffect, useState } from "react";
import { apiFetch, ensureCsrfCookie } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  async function refreshUser() {
    try {
      const data = await apiFetch("/api/auth/me/");
      setUser(data.user);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    ensureCsrfCookie().then(refreshUser);
  }, []);

  async function login(email, password, rememberMe = false) {
    const data = await apiFetch("/api/auth/login/", {
      method: "POST",
      body: JSON.stringify({ email, password, remember_me: rememberMe }),
    });
    setUser(data.user);
    return data.user;
  }

  async function logout() {
    await apiFetch("/api/auth/logout/", { method: "POST" });
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
