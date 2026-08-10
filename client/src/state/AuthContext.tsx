import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { login as loginRequest, setAuthToken, signup as signupRequest } from "../api";
import { User } from "../types";

interface AuthContextValue {
  user: User | null;
  token: string | null;
  login: (input: { email: string; password: string }) => Promise<void>;
  signup: (input: { name: string; email: string; password: string }) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(() => {
    const raw = localStorage.getItem("creditpath_user");
    return raw ? JSON.parse(raw) : null;
  });
  const [token, setToken] = useState<string | null>(() => {
    const storedToken = localStorage.getItem("creditpath_token");
    setAuthToken(storedToken);
    return storedToken;
  });

  useEffect(() => setAuthToken(token), [token]);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      token,
      login: async (input) => {
        const data = await loginRequest(input);
        setAuthToken(data.token);
        setUser(data.user);
        setToken(data.token);
        localStorage.setItem("creditpath_user", JSON.stringify(data.user));
        localStorage.setItem("creditpath_token", data.token);
      },
      signup: async (input) => {
        const data = await signupRequest(input);
        setAuthToken(data.token);
        setUser(data.user);
        setToken(data.token);
        localStorage.setItem("creditpath_user", JSON.stringify(data.user));
        localStorage.setItem("creditpath_token", data.token);
      },
      logout: () => {
        setAuthToken(null);
        setUser(null);
        setToken(null);
        localStorage.removeItem("creditpath_user");
        localStorage.removeItem("creditpath_token");
      }
    }),
    [user, token]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
