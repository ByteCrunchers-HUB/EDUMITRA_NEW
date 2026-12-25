import axios from "axios";
import { Platform } from "react-native";
import { useAuthStore } from "../store/authStore";

const DEFAULT_BASE =
  Platform.OS === "android"
    ? "http://10.0.2.2:8001/api/v1"
    : "http://localhost:8001/api/v1";

export const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL || DEFAULT_BASE;

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (err) => {
    const original = err.config;
    if (err.response?.status === 401 && !original?._retry) {
      const refresh = useAuthStore.getState().refreshToken;
      const user = useAuthStore.getState().user;
      if (refresh && user) {
        original._retry = true;
        try {
          const { data } = await axios.post(`${API_BASE_URL}/auth/refresh`, {
            refresh_token: refresh,
          });
          await useAuthStore.getState().setSession(user, data.access_token, data.refresh_token);
          original.headers.Authorization = `Bearer ${data.access_token}`;
          return api(original);
        } catch {
          await useAuthStore.getState().clearSession();
        }
      }
    }
    return Promise.reject(err);
  }
);
