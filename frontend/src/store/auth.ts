import { create } from "zustand";

interface AuthState {
  token: string | null;
  username: string | null;
  role: string | null;
  setAuth: (token: string, username: string, role: string) => void;
  clearAuth: () => void;
  getToken: () => string | null;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  token: typeof window !== "undefined" ? localStorage.getItem("access_token") : null,
  username: typeof window !== "undefined" ? localStorage.getItem("username") : null,
  role: typeof window !== "undefined" ? localStorage.getItem("role") : null,

  setAuth: (token, username, role) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("access_token", token);
      localStorage.setItem("username", username);
      localStorage.setItem("role", role);
    }
    set({ token, username, role });
  },

  clearAuth: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      localStorage.removeItem("username");
      localStorage.removeItem("role");
    }
    set({ token: null, username: null, role: null });
  },

  getToken: () => get().token,
}));
