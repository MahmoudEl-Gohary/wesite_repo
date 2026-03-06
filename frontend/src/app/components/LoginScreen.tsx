import { useState } from 'react';
import { Activity, Shield, Zap, Brain, Loader2 } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { login, signup } from '../../api/client';

interface LoginScreenProps {
  onLogin: () => void;
}

export function LoginScreen({ onLogin }: LoginScreenProps) {
  const [isSignUp, setIsSignUp] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (isSignUp && password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    setLoading(true);
    try {
      if (isSignUp) {
        await signup(email, password, fullName);
      } else {
        await login(email, password);
      }
      onLogin();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setLoading(false);
    }
  };

  const features = [
    { icon: Brain, title: 'AI-Powered Analysis', desc: 'Vision-Language Models for accurate diagnostics' },
    { icon: Zap, title: 'Instant Results', desc: 'Get diagnostic reports in seconds' },
    { icon: Shield, title: 'HIPAA Compliant', desc: 'Enterprise-grade security for patient data' },
  ];

  return (
    <div className="flex h-screen">
      {/* Left Side - Dark gradient with features */}
      <div className="hidden lg:flex lg:w-[55%] relative overflow-hidden bg-gradient-to-br from-slate-900 via-blue-950 to-slate-900">
        {/* Decorative grid pattern */}
        <div className="absolute inset-0 opacity-[0.03]" style={{ backgroundImage: 'radial-gradient(circle at 1px 1px, white 1px, transparent 0)', backgroundSize: '40px 40px' }} />
        
        {/* Glow effects */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-[500px] h-[500px] rounded-full bg-blue-500/10 blur-[120px]" />
        <div className="absolute bottom-0 left-0 w-[300px] h-[300px] rounded-full bg-cyan-500/10 blur-[100px]" />
        
        {/* Content */}
        <div className="relative z-10 flex flex-col justify-center w-full p-16">
          {/* Logo */}
          <div className="flex items-center gap-3 mb-16">
            <div className="p-3 rounded-2xl bg-blue-500 shadow-glow-blue">
              <Activity size={28} strokeWidth={2.5} className="text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white tracking-tight">RadiologyAI</h1>
              <p className="text-xs text-blue-400 font-medium tracking-widest uppercase">Vision-Language Medical Analysis</p>
            </div>
          </div>
          
          {/* Headline */}
          <div className="max-w-lg mb-12">
            <h2 className="text-4xl font-bold text-white leading-tight mb-4">
              Advanced Medical<br />
              <span className="bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">Imaging Analysis</span>
            </h2>
            <p className="text-lg text-slate-400 leading-relaxed">
              Powered by cutting-edge Vision-Language Models for accurate, 
              instant radiology insights and conversational diagnostics.
            </p>
          </div>

          {/* Feature cards */}
          <div className="space-y-4 max-w-md">
            {features.map((feature) => {
              const Icon = feature.icon;
              return (
                <div key={feature.title} className="flex items-start gap-4 p-4 rounded-xl bg-white/5 border border-white/10 backdrop-blur-sm">
                  <div className="p-2 rounded-lg bg-blue-500/20">
                    <Icon size={20} className="text-blue-400" />
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold text-white">{feature.title}</h3>
                    <p className="text-sm text-slate-400">{feature.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Right Side - Login/Signup Form */}
      <div className="w-full lg:w-[45%] flex items-center justify-center p-8 bg-white">
        <div className="w-full max-w-[420px]">
          {/* Mobile Logo */}
          <div className="lg:hidden flex items-center gap-3 mb-10 justify-center">
            <div className="p-2.5 rounded-xl bg-blue-500 shadow-glow-sm">
              <Activity size={24} strokeWidth={2.5} className="text-white" />
            </div>
            <h1 className="text-2xl font-bold text-slate-900 tracking-tight">RadiologyAI</h1>
          </div>

          <div className="mb-8">
            <h2 className="text-2xl font-bold mb-2 text-slate-900">
              {isSignUp ? 'Create Account' : 'Welcome back'}
            </h2>
            <p className="text-slate-500">
              {isSignUp 
                ? 'Sign up to start analyzing medical images' 
                : 'Sign in to continue your radiology analysis'}
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            {error && (
              <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-600">
                {error}
              </div>
            )}

            {isSignUp && (
              <div>
                <label htmlFor="fullName" className="block mb-2 text-sm text-slate-700 font-medium">
                  Full Name
                </label>
                <Input
                  id="fullName"
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Dr. John Smith"
                  className="h-12 rounded-xl border-slate-200 bg-slate-50 focus-visible:ring-blue-500/20 focus-visible:border-blue-500 focus-visible:bg-white transition-colors"
                  required
                />
              </div>
            )}

            <div>
              <label 
                htmlFor="email" 
                className="block mb-2 text-sm text-slate-700 font-medium"
              >
                Email Address
              </label>
              <Input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="your.email@hospital.com"
                className="h-12 rounded-xl border-slate-200 bg-slate-50 focus-visible:ring-blue-500/20 focus-visible:border-blue-500 focus-visible:bg-white transition-colors"
                required
              />
            </div>

            <div>
              <label 
                htmlFor="password" 
                className="block mb-2 text-sm text-slate-700 font-medium"
              >
                Password
              </label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                className="h-12 rounded-xl border-slate-200 bg-slate-50 focus-visible:ring-blue-500/20 focus-visible:border-blue-500 focus-visible:bg-white transition-colors"
                required
              />
            </div>

            {isSignUp && (
              <div>
                <label 
                  htmlFor="confirmPassword" 
                  className="block mb-2 text-sm text-slate-700 font-medium"
                >
                  Confirm Password
                </label>
                <Input
                  id="confirmPassword"
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Confirm your password"
                  className="h-12 rounded-xl border-slate-200 bg-slate-50 focus-visible:ring-blue-500/20 focus-visible:border-blue-500 focus-visible:bg-white transition-colors"
                  required
                />
              </div>
            )}

            {!isSignUp && (
              <div className="flex justify-end">
                <button
                  type="button"
                  className="text-sm text-blue-600 hover:text-blue-700 font-medium"
                >
                  Forgot Password?
                </button>
              </div>
            )}

            <Button
              type="submit"
              className="w-full h-12 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold shadow-lg shadow-blue-500/25 hover:shadow-blue-500/40 transition-all"
              size="lg"
              disabled={loading}
            >
              {loading ? (
                <><Loader2 size={18} className="animate-spin mr-2" /> {isSignUp ? 'Creating...' : 'Signing in...'}</>
              ) : (
                isSignUp ? 'Create Account' : 'Sign In'
              )}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <p className="text-slate-500 text-sm">
              {isSignUp ? 'Already have an account?' : "Don't have an account?"}{' '}
              <button
                onClick={() => setIsSignUp(!isSignUp)}
                className="text-blue-600 hover:text-blue-700 font-semibold"
              >
                {isSignUp ? 'Sign In' : 'Create Account'}
              </button>
            </p>
          </div>

          <div className="mt-10 pt-6 border-t border-slate-100 text-center">
            <p className="text-xs text-slate-400">Trusted by leading medical institutions worldwide</p>
          </div>
        </div>
      </div>
    </div>
  );
}
