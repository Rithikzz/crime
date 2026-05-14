import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, Lock, User, Eye, EyeOff, AlertCircle } from 'lucide-react';
import { useAuthStore } from '@/store/authStore';
import { Button, Input } from '@/components/ui';

type DemoAccount = {
  label: string;
  username: string;
  password: string;
  fallbackRoute: string;
};

const demoAccounts: DemoAccount[] = [
  { label: 'Admin', username: 'admin', password: 'admin123', fallbackRoute: '/admin' },
  { label: 'Officer: John Smith', username: 'jsmith', password: 'password123', fallbackRoute: '/cases' },
  { label: 'Officer: Jane Jones', username: 'jjones', password: 'password123', fallbackRoute: '/cases' },
  { label: 'Officer: Bob Lee', username: 'blee', password: 'password123', fallbackRoute: '/cases' },
  { label: 'Officer: Alice Williams', username: 'awilliams', password: 'password123', fallbackRoute: '/cases' },
  { label: 'Officer: Mike Johnson', username: 'mjohnson', password: 'password123', fallbackRoute: '/cases' },
];

function getHomeByRole(roleName?: string): string {
  switch (roleName) {
    case 'system_admin':
    case 'admin':
      return '/admin';
    case 'department_head':
    case 'data_analyst':
      return '/reports';
    case 'investigation_officer':
    case 'police_officer':
      return '/cases';
    case 'forensic_expert':
      return '/fir';
    default:
      return '/';
  }
}

export default function LoginPage() {
  const navigate = useNavigate();
  const { login, isLoading, error, clearError } = useAuthStore();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const loginAndRedirect = async (uname: string, pwd: string, fallbackRoute = '/') => {
    try {
      await login(uname, pwd);
      const currentUser = useAuthStore.getState().user;
      const targetRoute = currentUser?.role?.role_name
        ? getHomeByRole(currentUser.role.role_name)
        : fallbackRoute;
      navigate(targetRoute);
    } catch {
      // Error is handled by store
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await loginAndRedirect(username, password, '/');
  };

  const handleQuickLogin = async (account: DemoAccount) => {
    setUsername(account.username);
    setPassword(account.password);
    await loginAndRedirect(account.username, account.password, account.fallbackRoute);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-600 via-primary-700 to-primary-900 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-white rounded-2xl shadow-lg mb-4">
            <Shield className="w-12 h-12 text-primary-600" />
          </div>
          <h1 className="text-3xl font-bold text-white">CRMS</h1>
          <p className="text-primary-100 mt-2">Crime Record Management System</p>
        </div>

        {/* Login Card */}
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <h2 className="text-2xl font-bold text-secondary-900 mb-6 text-center">
            Sign in to your account
          </h2>

          {error && (
            <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3">
              <AlertCircle className="w-5 h-5 text-red-500 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm text-red-800">{error}</p>
                <button
                  onClick={clearError}
                  className="text-sm text-red-600 hover:text-red-800 mt-1"
                >
                  Dismiss
                </button>
              </div>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-secondary-700 mb-2">
                Username
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <User className="h-5 w-5 text-secondary-400" />
                </div>
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="input pl-10"
                  placeholder="Enter your username"
                  required
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-secondary-700 mb-2">
                Password
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Lock className="h-5 w-5 text-secondary-400" />
                </div>
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="input pl-10 pr-10"
                  placeholder="Enter your password"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute inset-y-0 right-0 pr-3 flex items-center"
                >
                  {showPassword ? (
                    <EyeOff className="h-5 w-5 text-secondary-400 hover:text-secondary-600" />
                  ) : (
                    <Eye className="h-5 w-5 text-secondary-400 hover:text-secondary-600" />
                  )}
                </button>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  className="w-4 h-4 rounded border-secondary-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-sm text-secondary-600">Remember me</span>
              </label>
              <a
                href="#"
                className="text-sm text-primary-600 hover:text-primary-700"
              >
                Forgot password?
              </a>
            </div>

            <Button
              type="submit"
              isLoading={isLoading}
              className="w-full"
              size="lg"
            >
              Sign In
            </Button>
          </form>

          {/* Quick Role Login */}
          <div className="mt-6">
            <p className="text-sm font-medium text-secondary-700 mb-2">Quick Role Login</p>
            <div className="grid grid-cols-1 gap-2">
              {demoAccounts.map((account) => (
                <button
                  key={account.username}
                  type="button"
                  onClick={() => handleQuickLogin(account)}
                  disabled={isLoading}
                  className="text-left px-3 py-2 rounded-lg border border-secondary-200 hover:border-primary-300 hover:bg-primary-50 transition-colors disabled:opacity-50"
                >
                  <span className="text-sm font-medium text-secondary-800">{account.label}</span>
                  <span className="block text-xs text-secondary-500">{account.username}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Demo Credentials */}
          <div className="mt-6 p-4 bg-secondary-50 rounded-lg">
            <p className="text-sm font-medium text-secondary-700 mb-2">
              Demo Credentials:
            </p>
            <div className="text-sm text-secondary-600 space-y-1">
              <p>
                <span className="font-medium">Username:</span> admin
              </p>
              <p>
                <span className="font-medium">Password:</span> admin123
              </p>
              <p className="pt-1 text-xs text-secondary-500">
                Quick buttons log in and route by role automatically.
              </p>
            </div>
          </div>
        </div>

        <p className="text-center text-primary-100 text-sm mt-6">
          Crime Record Management System v1.0
        </p>
      </div>
    </div>
  );
}
