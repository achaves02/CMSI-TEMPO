import { useState, useEffect } from 'react';
import { Mail, Lock, Eye, EyeOff } from 'lucide-react';
import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';

export function Login() {
  const navigate = useNavigate();
  const { setUserEmail, setUserProfile, userProfile } = useRoutine();
  const [isSignUp, setIsSignUp] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  // If already signed in, go straight through
  useEffect(() => {
    if (userProfile) navigate('/welcome');
  }, [userProfile]);

  const handleLogin = (loginEmail?: string, name?: string) => {
    const finalEmail = loginEmail || email || 'user@email.com';
    setUserProfile({ email: finalEmail, name });
    setUserEmail(finalEmail);
    navigate('/welcome');
  };

  return (
    <div className="min-h-screen flex flex-col px-6 py-12" style={{ background: 'var(--tempo-bg)' }}>

      {/* Decorative morning sky gradient at top */}
      <div
        className="absolute top-0 left-0 right-0 h-48 -z-10"
        style={{
          background: 'linear-gradient(180deg, rgba(186,230,253,0.35) 0%, transparent 100%)',
          pointerEvents: 'none',
        }}
      />

      {/* Logo */}
      <div className="flex justify-center mb-10 mt-6">
        <div
          className="w-20 h-20 rounded-full flex items-center justify-center"
          style={{
            background: 'rgba(2,132,199,0.08)',
            border: '1.5px solid rgba(2,132,199,0.25)',
            boxShadow: '0 4px 24px rgba(2,132,199,0.12)',
          }}
        >
          <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
            <circle cx="18" cy="18" r="17" stroke="var(--tempo-accent)" strokeWidth="1.5" />
            <path d="M10 13h16M18 13v11" stroke="var(--tempo-accent)" strokeWidth="2.5" strokeLinecap="round" />
          </svg>
        </div>
      </div>

      {/* Title */}
      <div className="text-center mb-10">
        <h1 className="text-3xl font-bold tracking-tight mb-1" style={{ color: 'var(--tempo-text)' }}>
          TEMPO
        </h1>
        <p className="text-sm" style={{ color: 'var(--tempo-text-muted)' }}>
          {isSignUp ? 'Create your account to get started' : 'Your morning, handled.'}
        </p>
      </div>

      {/* Social Login */}
      <div className="space-y-3 mb-6">
        <button
          onClick={() => handleLogin('amanda.afc@hotmail.com', 'Amanda Chaves')}
          className="w-full px-6 py-4 rounded-2xl font-medium flex items-center justify-center gap-3 transition-all active:scale-95"
          style={{ background: '#000000', color: '#ffffff' }}
        >
          <svg className="w-5 h-5" viewBox="0 0 24 24" fill="white">
            <path d="M17.05 20.28c-.98.95-2.05.88-3.08.4-1.09-.5-2.08-.48-3.24 0-1.44.62-2.2.44-3.06-.4C2.79 15.25 3.51 7.59 9.05 7.31c1.35.07 2.29.74 3.08.8 1.18-.24 2.31-.93 3.57-.84 1.51.12 2.65.72 3.4 1.8-3.12 1.87-2.38 5.98.48 7.13-.57 1.5-1.31 2.99-2.54 4.09l.01-.01zM12.03 7.25c-.15-2.23 1.66-4.07 3.74-4.25.29 2.58-2.34 4.5-3.74 4.25z"/>
          </svg>
          Continue with Apple
        </button>

        <button
          onClick={() => handleLogin('user@gmail.com')}
          className="w-full px-6 py-4 rounded-2xl font-medium flex items-center justify-center gap-3 transition-all active:scale-95"
          style={{
            background: 'var(--tempo-card)',
            border: '1px solid var(--tempo-border-md)',
            color: 'var(--tempo-text)',
            boxShadow: '0 1px 4px rgba(0,0,0,0.05)',
          }}
        >
          <svg className="w-5 h-5" viewBox="0 0 24 24">
            <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
            <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
            <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
            <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
          </svg>
          Continue with Google
        </button>
      </div>

      {/* Divider */}
      <div className="flex items-center gap-4 mb-6">
        <div className="flex-1 h-px" style={{ background: 'var(--tempo-border-md)' }} />
        <span className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>or</span>
        <div className="flex-1 h-px" style={{ background: 'var(--tempo-border-md)' }} />
      </div>

      {/* Email Form */}
      <form onSubmit={(e) => { e.preventDefault(); handleLogin(); }} className="space-y-4 mb-6">
        <div>
          <label htmlFor="email" className="block text-xs font-medium mb-2" style={{ color: 'var(--tempo-text-muted)' }}>
            Email
          </label>
          <div className="relative">
            <Mail className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4" style={{ color: 'var(--tempo-text-dim)' }} />
            <input
              id="email" type="email" value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="your@email.com"
              className="w-full pl-11 pr-4 py-3.5 rounded-2xl text-sm focus:outline-none transition-all"
              style={{
                background: 'var(--tempo-card)',
                border: '1.5px solid var(--tempo-border-md)',
                color: 'var(--tempo-text)',
              }}
            />
          </div>
        </div>

        <div>
          <label htmlFor="password" className="block text-xs font-medium mb-2" style={{ color: 'var(--tempo-text-muted)' }}>
            Password
          </label>
          <div className="relative">
            <Lock className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4" style={{ color: 'var(--tempo-text-dim)' }} />
            <input
              id="password" type={showPassword ? 'text' : 'password'} value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full pl-11 pr-12 py-3.5 rounded-2xl text-sm focus:outline-none transition-all"
              style={{
                background: 'var(--tempo-card)',
                border: '1.5px solid var(--tempo-border-md)',
                color: 'var(--tempo-text)',
              }}
            />
            <button
              type="button" onClick={() => setShowPassword(!showPassword)}
              className="absolute right-4 top-1/2 -translate-y-1/2"
              style={{ color: 'var(--tempo-text-dim)' }}
            >
              {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
        </div>

        {!isSignUp && (
          <div className="text-right">
            <button type="button" className="text-xs" style={{ color: 'var(--tempo-accent)' }}>
              Forgot password?
            </button>
          </div>
        )}

        <button
          type="submit"
          className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95 mt-2"
          style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
        >
          {isSignUp ? 'Create Account' : 'Sign In'}
        </button>
      </form>

      {/* Toggle */}
      <div className="text-center">
        <p className="text-sm" style={{ color: 'var(--tempo-text-muted)' }}>
          {isSignUp ? 'Already have an account?' : "Don't have an account?"}{' '}
          <button onClick={() => setIsSignUp(!isSignUp)} className="font-semibold" style={{ color: 'var(--tempo-accent)' }}>
            {isSignUp ? 'Sign In' : 'Sign Up'}
          </button>
        </p>
      </div>

      <div className="mt-auto pt-8">
        <p className="text-xs text-center" style={{ color: 'var(--tempo-text-dim)' }}>
          By continuing, you agree to our Terms of Service and Privacy Policy
        </p>
      </div>
    </div>
  );
}
