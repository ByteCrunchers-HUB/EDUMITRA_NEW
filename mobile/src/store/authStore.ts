import { Platform } from "react-native";
import * as SecureStore from "expo-secure-store";
import { create } from "zustand";
import { ThemeMode } from "../theme/tokens";

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  roles: string[];
  primary_role: string;
}

interface AuthState {
  user: AuthUser | null;
  accessToken: string | null;
  refreshToken: string | null;
  theme: ThemeMode;
  hydrated: boolean;
  setSession: (user: AuthUser, accessToken: string, refreshToken: string) => Promise<void>;
  clearSession: () => Promise<void>;
  hydrate: () => Promise<void>;
  toggleTheme: () => void;
}

const STORAGE_KEY = "edumitra_session_v1";

async function saveRaw(val: string) {
  if (Platform.OS === "web") {
    localStorage.setItem(STORAGE_KEY, val);
  } else {
    await SecureStore.setItemAsync(STORAGE_KEY, val);
  }
}

async function readRaw(): Promise<string | null> {
  if (Platform.OS === "web") {
    return localStorage.getItem(STORAGE_KEY);
  }
  return SecureStore.getItemAsync(STORAGE_KEY);
}

async function deleteRaw() {
  if (Platform.OS === "web") {
    localStorage.removeItem(STORAGE_KEY);
  } else {
    await SecureStore.deleteItemAsync(STORAGE_KEY);
  }
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  accessToken: null,
  refreshToken: null,
  theme: "light",
  hydrated: false,

  setSession: async (user, accessToken, refreshToken) => {
    await saveRaw(JSON.stringify({ user, accessToken, refreshToken }));
    set({ user, accessToken, refreshToken });
  },

  clearSession: async () => {
    await deleteRaw();
    set({ user: null, accessToken: null, refreshToken: null });
  },

  hydrate: async () => {
    try {
      const raw = await readRaw();
      if (raw) {
        const parsed = JSON.parse(raw);
        set({
          user: parsed.user ?? null,
          accessToken: parsed.accessToken ?? null,
          refreshToken: parsed.refreshToken ?? null,
          hydrated: true,
        });
        return;
      }
    } catch {
      // ignore corrupted cache
    }
    set({ hydrated: true });
  },

  toggleTheme: () => set((s) => ({ theme: s.theme === "light" ? "dark" : "light" })),
}));
