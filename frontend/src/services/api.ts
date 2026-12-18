import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = localStorage.getItem('cs_access_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as InternalAxiosRequestConfig & { _retry?: boolean };
    if (error.response?.status === 401 && original && !original._retry) {
      const refresh = localStorage.getItem('cs_refresh_token');
      if (refresh) {
        original._retry = true;
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/refresh/`, { refresh });
          const newAccess = res.data.access;
          localStorage.setItem('cs_access_token', newAccess);
          if (res.data.refresh) {
            localStorage.setItem('cs_refresh_token', res.data.refresh);
          }
          if (original.headers) {
            original.headers.Authorization = `Bearer ${newAccess}`;
          }
          return api(original);
        } catch {
          localStorage.removeItem('cs_access_token');
          localStorage.removeItem('cs_refresh_token');
        }
      }
    }
    return Promise.reject(error);
  },
);

export function getWebSocketUrl(path = '/ws/alerts/'): string {
  const wsEnv = import.meta.env.VITE_WS_BASE_URL;
  if (wsEnv) {
    return `${wsEnv}${path.replace('/ws', '')}`;
  }
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${proto}//${window.location.host}${path}`;
}

export default api;
