import { create } from "zustand";
import { User } from "@/types";
import { api } from "@/lib/api";

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (token: string, refresh: string, user: User) => void;
  logout: () => void;
  checkMe: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,

  login: (token, refresh, user) => {
    localStorage.setItem("webvault_token", token);
    localStorage.setItem("webvault_refresh", refresh);
    set({ user, isAuthenticated: true, isLoading: false });
  },

  logout: () => {
    localStorage.removeItem("webvault_token");
    localStorage.removeItem("webvault_refresh");
    set({ user: null, isAuthenticated: false, isLoading: false });
  },

  checkMe: async () => {
    set({ isLoading: true });
    try {
      const token = localStorage.getItem("webvault_token");
      if (!token) {
        set({ user: null, isAuthenticated: false, isLoading: false });
        return;
      }
      const res = await api.get("/auth/me");
      set({ user: res.data, isAuthenticated: true, isLoading: false });
    } catch (err) {
      localStorage.removeItem("webvault_token");
      localStorage.removeItem("webvault_refresh");
      set({ user: null, isAuthenticated: false, isLoading: false });
    }
  },
}));
