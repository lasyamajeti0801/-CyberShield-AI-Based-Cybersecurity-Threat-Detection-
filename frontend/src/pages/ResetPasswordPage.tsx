import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { KeyRound } from 'lucide-react';
import { useToast } from '../hooks/useContexts';
import api from '../services/api';

export function ResetPasswordPage() {
  const { showToast } = useToast();
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [step, setStep] = useState<'request' | 'confirm'>('request');

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/auth/password-reset/', { email });
    showToast('Reset request processed. Enter your reset token below.', 'info');
    setStep('confirm');
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/auth/password-reset/confirm/', {
        token,
        new_password: newPassword,
      });
      showToast('Password updated. You can now sign in.', 'success');
    } catch {
      showToast('Invalid or expired reset token.', 'error');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-cyber-black text-slate-100 p-4">
      <div className="w-full max-w-md rounded-2xl border border-cyber-border bg-cyber-navy/90 p-8 shadow-2xl">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2.5 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-cyan-400">
            <KeyRound className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold">Password Reset</h1>
            <p className="text-xs text-slate-400">Request or confirm a password reset token</p>
          </div>
        </div>

        {step === 'request' ? (
          <form onSubmit={requestReset} className="space-y-4">
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Account email"
              className="w-full px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
            />
            <button
              type="submit"
              className="w-full py-2.5 rounded-xl font-semibold text-sm bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
            >
              Request Reset Token
            </button>
            <button
              type="button"
              onClick={() => setStep('confirm')}
              className="w-full text-xs text-purple-400 hover:underline"
            >
              Already have a token? Confirm here
            </button>
          </form>
        ) : (
          <form onSubmit={confirmReset} className="space-y-4">
            <input
              type="text"
              required
              value={token}
              onChange={(e) => setToken(e.target.value)}
              placeholder="Reset token"
              className="w-full px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
            />
            <input
              type="password"
              required
              minLength={10}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="New password (min 10 chars)"
              className="w-full px-3 py-2.5 rounded-xl border border-cyber-border bg-cyber-black/70 text-sm focus:outline-none focus:border-cyan-500"
            />
            <button
              type="submit"
              className="w-full py-2.5 rounded-xl font-semibold text-sm bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
            >
              Confirm New Password
            </button>
          </form>
        )}

        <p className="mt-5 text-center text-xs text-slate-400">
          <Link to="/login" className="text-cyan-400 hover:underline">
            Back to Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
