import { useState, useRef, useEffect } from 'react';
import { LogOut, User } from 'lucide-react';
import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';

export function UserMenu() {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();
  const { userEmail, resetAll } = useRoutine();

  // Close when clicking outside
  useEffect(() => {
    function handleClickOutside(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleLogout = () => {
    resetAll();
    localStorage.removeItem('routineAdjustment');
    setOpen(false);
    navigate('/');
  };

  // Derive display name from email or fall back to "A"
  const displayName = userEmail
    ? userEmail.split('@')[0]
    : 'You';
  const initial = (userEmail ? userEmail[0] : 'A').toUpperCase();

  return (
    <div ref={ref} className="relative">
      {/* Avatar button */}
      <button
        onClick={() => setOpen(!open)}
        className="w-9 h-9 rounded-full flex items-center justify-center text-sm font-semibold transition-all active:scale-95"
        style={{
          background: open ? 'var(--tempo-accent)' : 'var(--tempo-card-alt)',
          color: open ? '#0f172a' : 'var(--tempo-accent)',
          border: `1.5px solid ${open ? 'var(--tempo-accent)' : 'var(--tempo-border-md)'}`,
        }}
      >
        {initial}
      </button>

      {/* Dropdown */}
      {open && (
        <div
          className="absolute right-0 top-11 w-56 rounded-2xl overflow-hidden z-50"
          style={{
            background: 'var(--tempo-card)',
            border: '1px solid var(--tempo-border-md)',
            boxShadow: '0 8px 32px rgba(120, 80, 20, 0.12), 0 2px 8px rgba(0,0,0,0.06)',
          }}
        >
          {/* Profile row */}
          <div
            className="flex items-center gap-3 px-4 py-3.5"
            style={{ borderBottom: '1px solid var(--tempo-border)' }}
          >
            <div
              className="w-9 h-9 rounded-full flex items-center justify-center text-sm font-semibold flex-shrink-0"
              style={{ background: 'var(--tempo-accent-bg)', color: 'var(--tempo-accent)' }}
            >
              {initial}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium truncate" style={{ color: 'var(--tempo-text)' }}>
                {displayName}
              </p>
              {userEmail && (
                <p className="text-xs truncate" style={{ color: 'var(--tempo-text-dim)' }}>
                  {userEmail}
                </p>
              )}
            </div>
          </div>

          {/* Menu items */}
          <div className="py-1.5">
            <button
              onClick={() => setOpen(false)}
              className="w-full flex items-center gap-3 px-4 py-3 text-sm transition-colors text-left"
              style={{ color: 'var(--tempo-text-muted)' }}
              onMouseEnter={e => (e.currentTarget.style.background = 'var(--tempo-card-alt)')}
              onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}
            >
              <User className="w-4 h-4" />
              Profile
            </button>
            <button
              onClick={handleLogout}
              className="w-full flex items-center gap-3 px-4 py-3 text-sm transition-colors text-left"
              style={{ color: 'var(--tempo-red)' }}
              onMouseEnter={e => (e.currentTarget.style.background = 'var(--tempo-red-bg)')}
              onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}
            >
              <LogOut className="w-4 h-4" />
              Sign Out
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
