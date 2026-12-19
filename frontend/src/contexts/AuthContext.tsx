import React, { useCallback, useEffect, useState } from 'react';
import { AuthContext } from '../hooks/useContexts';
import api from '../services/api';
import { User } from '../types';

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem('cs_access_token');
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get<User>('/auth/me/');
      setUser(res.data);
    } catch {
      localStorage.removeItem('cs_access_token');
      localStorage.removeItem('cs_refresh_token');
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const login = async (username: string, password: string) => {
    const res = await api.post('/auth/login/', { username, password });
    localStorage.setItem('cs_access_token', res.data.access);
    localStorage.setItem('cs_refresh_token', res.data.refresh);
    setUser(res.data.user);
  };

  const register = async (payload: Record<string, string>) => {
    await api.post('/auth/register/', payload);
  };

  const logout = async () => {
    const refresh = localStorage.getItem('cs_refresh_token');
    try {
      if (refresh) {
        await api.post('/auth/logout/', { refresh });
      }
    } catch {
      // Clear local session regardless
    } finally {
      localStorage.removeItem('cs_access_token');
      localStorage.removeItem('cs_refresh_token');
      setUser(null);
    }
  };

  const canWrite = Boolean(user && user.role !== 'VIEWER');
  const isAdmin = Boolean(
    user && (user.role === 'SUPER_ADMIN' || user.role === 'SECURITY_ADMIN'),
  );

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, logout, refreshUser, canWrite, isAdmin }}
    >
      {children}
    </AuthContext.Provider>
  );
}
