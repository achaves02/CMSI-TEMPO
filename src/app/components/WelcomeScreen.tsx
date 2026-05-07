import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';
import { UserMenu } from './UserMenu';

export function WelcomeScreen() {
  const navigate = useNavigate();
  const { resetAll, userProfile, homeAddress, selectedCourse } = useRoutine();

  const isReturning = !!(homeAddress && selectedCourse);
  const firstName = userProfile?.name?.split(' ')[0];

  const handleStart = () => {
    resetAll();
    navigate('/setup');
  };

  return (
    <div className="min-h-screen flex flex-col px-6 py-12 relative overflow-hidden" style={{ background: 'var(--tempo-bg)' }}>

      {/* Morning sky wash */}
      <div
        className="absolute top-0 left-0 right-0 h-64 -z-10"
        style={{
          background: 'linear-gradient(180deg, rgba(186,230,253,0.5) 0%, rgba(253,248,240,0) 100%)',
          pointerEvents: 'none',
        }}
      />

      {/* Top bar */}
      <div className="flex justify-end mb-4">
        <UserMenu />
      </div>

      {/* Centered content */}
      <div className="flex-1 flex flex-col items-center justify-center">

        {/* Clock ring illustration */}
        <div className="relative mb-10">
          <div
            className="w-32 h-32 rounded-full flex items-center justify-center"
            style={{
              background: 'rgba(2,132,199,0.07)',
              border: '1.5px solid rgba(2,132,199,0.2)',
              boxShadow: '0 4px 32px rgba(2,132,199,0.1)',
            }}
          >
            <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
              <circle cx="32" cy="32" r="28" stroke="var(--tempo-accent)" strokeWidth="1.5" strokeOpacity="0.2" />
              <circle cx="32" cy="32" r="28" stroke="var(--tempo-accent)" strokeWidth="2.5" strokeLinecap="round" strokeDasharray="132 44" strokeDashoffset="11" transform="rotate(-90 32 32)" />
              <line x1="32" y1="32" x2="32" y2="19" stroke="var(--tempo-accent)" strokeWidth="2.5" strokeLinecap="round" />
              <line x1="32" y1="32" x2="42" y2="38" stroke="var(--tempo-accent)" strokeWidth="2" strokeLinecap="round" />
              <circle cx="32" cy="32" r="3" fill="var(--tempo-accent)" />
            </svg>
          </div>
          <div className="absolute inset-0 rounded-full blur-3xl -z-10" style={{ background: 'rgba(251,191,36,0.12)' }} />
        </div>

        <h1 className="text-4xl font-bold tracking-tight mb-2 text-center" style={{ color: 'var(--tempo-text)', letterSpacing: '-0.03em' }}>
          TEMPO
        </h1>
        <p className="text-sm font-semibold mb-3" style={{ color: 'var(--tempo-accent)' }}>
          {isReturning && firstName ? `Welcome back, ${firstName}` : 'Day-to-Day Companion'}
        </p>
        <p className="text-base text-center leading-relaxed max-w-xs mb-10" style={{ color: 'var(--tempo-text-muted)' }}>
          {isReturning
            ? `Your routine for ${selectedCourse?.title ?? 'your class'} is ready.`
            : "Tell us your routine and we'll calculate exactly when to wake up — every single day."}
        </p>

        {/* Feature pills */}
        {!isReturning && (
          <div className="flex flex-wrap justify-center gap-2 mb-10">
            {['Smart wake-up times', 'Traffic-aware', 'Personalized'].map((f) => (
              <span key={f} className="text-xs px-3 py-1.5 rounded-full font-medium" style={{ background: 'rgba(2,132,199,0.08)', border: '1px solid rgba(2,132,199,0.18)', color: 'var(--tempo-accent)' }}>
                {f}
              </span>
            ))}
          </div>
        )}

        <div className={`w-full max-w-xs space-y-3 ${!isReturning ? '' : 'mt-2'}`}>
          {isReturning && (
            <button
              onClick={() => navigate('/timeline')}
              className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95"
              style={{ background: 'var(--tempo-accent)', color: '#ffffff', boxShadow: '0 4px 16px rgba(2,132,199,0.25)' }}
            >
              View My Morning →
            </button>
          )}
          <button
            onClick={handleStart}
            className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95"
            style={{
              background: isReturning ? 'var(--tempo-card)' : 'var(--tempo-accent)',
              color: isReturning ? 'var(--tempo-text-muted)' : '#ffffff',
              border: isReturning ? '1px solid var(--tempo-border-md)' : 'none',
              boxShadow: isReturning ? 'none' : '0 4px 16px rgba(2,132,199,0.25)',
            }}
          >
            {isReturning ? 'Set Up New Routine' : 'Get Started'}
          </button>
        </div>
      </div>
    </div>
  );
}
