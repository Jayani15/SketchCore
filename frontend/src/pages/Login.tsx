import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Lock, Mail, ArrowRight, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { apiClient } from '../services/api';

export const Login: React.FC = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [isRegistering, setIsRegistering] = useState(false);
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('student@prepfaster.com');
  const [password, setPassword] = useState('student123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const endpoint = isRegistering ? '/auth/register' : '/auth/login';
      const payload = isRegistering
        ? { full_name: fullName, email, password }
        : { email, password };
      const res = await apiClient.post(endpoint, payload);
      if (res.data?.success) {
        login(res.data.data.access_token, res.data.data.user);
        navigate('/dashboard');
      } else {
        setError(res.data?.error || 'Could not complete your request');
      }
    } catch (err: any) {
      const response = err.response?.data;
      const detail = response?.detail;
      setError(
        typeof detail === 'string'
          ? detail
          : response?.error || detail?.error || 'Unable to connect to PrepFaster server',
      );
    } finally {
      setLoading(false);
    }
  };

  const toggleRegistration = () => {
    setIsRegistering(!isRegistering);
    setFullName('');
    setEmail('');
    setPassword('');
    setError('');
  };

  const handleFillDemo = (type: 'student' | 'admin') => {
    if (type === 'student') {
      setEmail('student@prepfaster.com');
      setPassword('student123');
    } else {
      setEmail('admin@prepfaster.com');
      setPassword('admin123');
    }
  };

  return (
    <div className="min-h-screen bg-surface-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-3xl border border-surface-200 shadow-xl max-w-md w-full p-8 space-y-6">
        {/* Brand Logo */}
        <div className="text-center space-y-2">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-brand-700 to-brand-500 text-white font-bold text-2xl flex items-center justify-center mx-auto shadow-md shadow-brand-500/25">
            P
          </div>
          <h1 className="text-2xl font-bold text-surface-900 tracking-tight">
            {isRegistering ? 'Create your student account' : 'Sign in to PrepFaster'}
          </h1>
          <p className="text-xs text-surface-500">
            {isRegistering ? 'Start your UCEED preparation journey' : 'Intelligent Examination Preparation Platform'}
          </p>
        </div>

        {error && (
          <div className="p-3 bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold rounded-xl text-center">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {isRegistering && (
            <div>
              <label htmlFor="full-name" className="text-xs font-bold text-surface-600 block mb-1">Full Name</label>
              <input
                id="full-name"
                type="text"
                required
                minLength={1}
                maxLength={100}
                autoComplete="name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Your full name"
                className="w-full px-4 py-2.5 text-xs rounded-xl border border-surface-200 focus:border-brand-500 outline-none"
              />
            </div>
          )}
          <div>
            <label htmlFor="email" className="text-xs font-bold text-surface-600 block mb-1">Email Address</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-surface-400 absolute left-3.5 top-3" />
              <input
                id="email"
                type="email"
                required
                maxLength={254}
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@example.com"
                className="w-full pl-10 pr-4 py-2.5 text-xs rounded-xl border border-surface-200 focus:border-brand-500 outline-none"
              />
            </div>
          </div>

          <div>
            <label htmlFor="password" className="text-xs font-bold text-surface-600 block mb-1">Password</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-surface-400 absolute left-3.5 top-3" />
              <input
                id="password"
                type="password"
                required
                minLength={isRegistering ? 8 : undefined}
                maxLength={isRegistering ? 128 : undefined}
                autoComplete={isRegistering ? 'new-password' : 'current-password'}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full pl-10 pr-4 py-2.5 text-xs rounded-xl border border-surface-200 focus:border-brand-500 outline-none"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-bold text-xs rounded-xl shadow-xs transition-colors flex items-center justify-center gap-1.5"
          >
            {loading ? 'Please wait...' : isRegistering ? 'Create Student Account' : 'Sign In'} <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </form>

        <div className="text-center">
          <button
            type="button"
            onClick={toggleRegistration}
            className="text-xs font-semibold text-brand-700 hover:text-brand-800"
          >
            {isRegistering ? 'Already have an account? Sign in' : 'New here? Create a student account'}
          </button>
        </div>

        {/* Demo Credentials Shortcuts */}
        {!isRegistering && (
          <div className="pt-4 border-t border-surface-100 text-center space-y-2">
            <p className="text-[11px] font-semibold text-surface-400">Quick Demo Accounts:</p>
            <div className="flex justify-center gap-2">
              <button
                type="button"
                onClick={() => handleFillDemo('student')}
                className="px-3 py-1 bg-surface-100 hover:bg-surface-200 text-surface-700 font-semibold text-xs rounded-lg transition-colors"
              >
                Fill Student
              </button>
              <button
                type="button"
                onClick={() => handleFillDemo('admin')}
                className="px-3 py-1 bg-surface-100 hover:bg-surface-200 text-surface-700 font-semibold text-xs rounded-lg transition-colors"
              >
                Fill Admin
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
