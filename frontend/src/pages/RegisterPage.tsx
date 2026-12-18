import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ShieldPlus } from 'lucide-react';
import { useAuth, useToast } from '../hooks/useContexts';

export function RegisterPage() {
  const { register } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    department: 'Security Operations',
    password: '',
    password_confirm: '',
  });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (form.password !== form.password_confirm) {
      setError('Passwords do not match.');
      return;
    }
    setSubmitting(true);
    try {
      await register(form);
      showToast('Account registered. Sign in with your new credentials.', 'success');
      navigate('/login');
    } catch {
      setError('Registration failed. Ensure password is 10+ chars and username/email is unique.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-cyber-black text-slate-100 p-4">
      <div className="w-full max-w-lg rounded-2xl border border-cyber-border bg-cyber-navy/90 p-8 shadow-2xl">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2.5 rounded-xl bg-purple-500/15 border border-purple-500/30 text-purple-400">
            <ShieldPlus className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold">Register CyberShield Account</h1>
            <p className="text-xs text-slate-400">New self-registrations start as Read-only Viewer</p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3">
          {error && (
            <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs text-rose-300">
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              type="text"
              required
              placeholder="First name"
              value={form.first_name}
              onChange={(e) => setForm({ ...form, first_name: e.target.value })}
              className="px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
            />
            <input
              type="text"
              required
              placeholder="Last name"
              value={form.last_name}
              onChange={(e) => setForm({ ...form, last_name: e.target.value })}
              className="px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
            />
          </div>

          <input
            type="text"
            required
            placeholder="Username"
            value={form.username}
            onChange={(e) => setForm({ ...form, username: e.target.value })}
            className="w-full px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
          />

          <input
            type="email"
            required
            placeholder="Corporate email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            className="w-full px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
          />

          <input
            type="password"
            required
            minLength={10}
            placeholder="Password (min 10 chars)"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="w-full px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
          />

          <input
            type="password"
            required
            minLength={10}
            placeholder="Confirm password"
            value={form.password_confirm}
            onChange={(e) => setForm({ ...form, password_confirm: e.target.value })}
            className="w-full px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
          />

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-2.5 rounded-xl font-semibold text-sm bg-gradient-to-r from-cyan-500 to-purple-600 text-white hover:opacity-90 disabled:opacity-60"
          >
            {submitting ? 'Registering...' : 'Register'}
          </button>
        </form>

        <p className="mt-4 text-center text-xs text-slate-400">
          Already registered?{' '}
          <Link to="/login" className="text-cyan-400 hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
