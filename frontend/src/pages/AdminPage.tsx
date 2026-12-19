import React, { useCallback, useEffect, useState } from 'react';
import { UserCog } from 'lucide-react';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, User, UserRole } from '../types';

const ROLES: UserRole[] = [
  'SUPER_ADMIN',
  'SECURITY_ADMIN',
  'SECURITY_ANALYST',
  'INCIDENT_MANAGER',
  'VIEWER',
];

export function AdminPage() {
  const { showToast } = useToast();
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [role, setRole] = useState<UserRole>('SECURITY_ANALYST');
  const [password, setPassword] = useState('');

  const loadUsers = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<User>>('/auth/users/');
      setUsers(res.data.results);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadUsers();
  }, [loadUsers]);

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/auth/users/', { username, email, role, password });
      setUsername('');
      setEmail('');
      setPassword('');
      showToast('User provisioned successfully.', 'success');
      await loadUsers();
    } catch {
      showToast('Could not create user. Check password strength and uniqueness.', 'error');
    }
  };

  const changeRole = async (id: string, nextRole: UserRole) => {
    await api.patch(`/auth/users/${id}/`, { role: nextRole });
    showToast('User role updated.', 'success');
    await loadUsers();
  };

  const toggleLock = async (u: User) => {
    await api.patch(`/auth/users/${u.id}/`, { is_locked: !u.is_locked });
    showToast(u.is_locked ? 'Account unlocked.' : 'Account locked.', 'info');
    await loadUsers();
  };

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Administration & RBAC Management</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Centralized user provisioning, role assignment, and account lock controls.
        </p>
      </div>

      <form
        onSubmit={(e) => void handleCreateUser(e)}
        className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 grid grid-cols-1 sm:grid-cols-5 gap-3"
      >
        <div className="sm:col-span-5 flex items-center gap-2 font-semibold">
          <UserCog className="w-5 h-5 text-purple-400" />
          <span>Provision User Account</span>
        </div>
        <input
          required
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
        />
        <input
          required
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
        />
        <select
          value={role}
          onChange={(e) => setRole(e.target.value as UserRole)}
          aria-label="New user role"
          className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
        >
          {ROLES.map((r) => (
            <option key={r} value={r}>
              {r}
            </option>
          ))}
        </select>
        <input
          required
          type="password"
          minLength={10}
          placeholder="Password (10+ chars)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
        />
        <button
          type="submit"
          className="py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
        >
          Create User
        </button>
      </form>

      <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="text-xs uppercase text-slate-400 border-b border-slate-200 dark:border-cyber-border">
            <tr>
              <th className="py-2 pr-3">Username</th>
              <th className="py-2 pr-3">Email</th>
              <th className="py-2 pr-3">Role</th>
              <th className="py-2 pr-3">Status</th>
              <th className="py-2">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-cyber-border/70">
            {users.map((u) => (
              <tr key={u.id}>
                <td className="py-2.5 pr-3 font-medium">{u.username}</td>
                <td className="py-2.5 pr-3">{u.email}</td>
                <td className="py-2.5 pr-3">
                  <select
                    value={u.role}
                    onChange={(e) => void changeRole(u.id, e.target.value as UserRole)}
                    aria-label={`Change role for ${u.username}`}
                    className="px-2 py-1 text-xs rounded-lg border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
                  >
                    {ROLES.map((r) => (
                      <option key={r} value={r}>
                        {r}
                      </option>
                    ))}
                  </select>
                </td>
                <td className="py-2.5 pr-3">
                  <SeverityBadge value={u.is_locked ? 'CRITICAL' : 'ACTIVE'} />
                </td>
                <td className="py-2.5">
                  <button
                    type="button"
                    onClick={() => void toggleLock(u)}
                    className="px-2.5 py-1 rounded-lg text-xs border border-slate-200 dark:border-cyber-border hover:border-cyan-500"
                  >
                    {u.is_locked ? 'Unlock' : 'Lock'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
