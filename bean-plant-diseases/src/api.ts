import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';

/**
 * API base URL.
 * - Web build served by Django: leave VITE_API_BASE_URL empty (same origin).
 * - Native (Capacitor) / `ionic serve`: set VITE_API_BASE_URL in `.env`,
 *   e.g. https://api.example.com  (see .env.example).
 */
export const BASE_API: string = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '');

const ACCESS_KEY = 'token';
const REFRESH_KEY = 'refreshToken';
const USERNAME_KEY = 'username';

export const auth = {
  getAccess: () => localStorage.getItem(ACCESS_KEY),
  getRefresh: () => localStorage.getItem(REFRESH_KEY),
  getUsername: () => localStorage.getItem(USERNAME_KEY),
  isLoggedIn: () => Boolean(localStorage.getItem(REFRESH_KEY) || localStorage.getItem(ACCESS_KEY)),
  save(access: string, refresh?: string, username?: string) {
    localStorage.setItem(ACCESS_KEY, access);
    if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
    if (username) localStorage.setItem(USERNAME_KEY, username);
  },
  clear() {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
    localStorage.removeItem(USERNAME_KEY);
  },
};

export const api = axios.create({ baseURL: `${BASE_API}/api`, timeout: 60_000 });

api.interceptors.request.use((config) => {
  const token = auth.getAccess();
  if (token) config.headers.set('Authorization', `Bearer ${token}`);
  return config;
});

let refreshing: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  const refresh = auth.getRefresh();
  if (!refresh) return null;
  try {
    const { data } = await axios.post(`${BASE_API}/api/token/refresh/`, { refresh });
    auth.save(data.access, data.refresh);
    return data.access as string;
  } catch {
    return null;
  }
}

type RetriableConfig = InternalAxiosRequestConfig & { _retried?: boolean };

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as RetriableConfig | undefined;
    if (error.response?.status === 401 && original && !original._retried) {
      original._retried = true;
      refreshing = refreshing ?? refreshAccessToken().finally(() => (refreshing = null));
      const token = await refreshing;
      if (token) {
        original.headers.set('Authorization', `Bearer ${token}`);
        return api(original);
      }
      auth.clear();
      if (!window.location.pathname.startsWith('/login')) window.location.assign('/login');
    }
    return Promise.reject(error);
  },
);

/** Best human-readable message from an API error. */
export function errorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError(error)) {
    if (!error.response) return 'Cannot reach the server. Check your internet connection.';
    const data = error.response.data as Record<string, unknown> | undefined;
    if (data && typeof data.message === 'string' && data.message) return data.message;
    if (data && typeof data.detail === 'string') return data.detail;
  }
  return fallback;
}

export async function login(username: string, password: string) {
  const { data } = await axios.post(`${BASE_API}/api/token/`, { username, password });
  auth.save(data.access, data.refresh, username);
}

export async function logout() {
  const refresh = auth.getRefresh();
  auth.clear();
  if (refresh) {
    try {
      await axios.post(`${BASE_API}/api/token/logout/`, { refresh });
    } catch {
      /* token already invalid: nothing to do */
    }
  }
}

export interface Usage {
  daily_quota: number | null;
  used_last_24h: number;
  remaining: number | null;
}

export interface Me {
  id: number;
  username: string;
  email: string;
  is_staff: boolean;
  usage: Usage;
}
