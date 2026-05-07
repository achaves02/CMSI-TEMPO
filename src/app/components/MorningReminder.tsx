import { Clock, ArrowRight, Coffee, CheckCircle } from 'lucide-react';
import { useRoutine } from '../context/RoutineContext';
import { useState } from 'react';
import { UserMenu } from './UserMenu';

export function MorningReminder() {
  const { routineData, eventData } = useRoutine();
  const [dismissed, setDismissed] = useState(false);

  const [eventHours, eventMinutes] = eventData.startTime.split(':').map(Number);
  const eventTime = eventHours * 60 + eventMinutes;
  const arrivalPreferenceMinutes = parseInt(eventData.arrivalPreference);
  const arriveTime = eventTime - arrivalPreferenceMinutes;
  const leaveTime = arriveTime - 60;

  const formatTime = (minutes: number) => {
    let mins = minutes;
    while (mins < 0) mins += 24 * 60;
    while (mins >= 24 * 60) mins -= 24 * 60;
    const hours = Math.floor(mins / 60);
    const min = mins % 60;
    const p = hours >= 12 ? 'PM' : 'AM';
    const dh = hours > 12 ? hours - 12 : hours === 0 ? 12 : hours;
    return `${dh}:${min.toString().padStart(2, '0')} ${p}`;
  };

  if (dismissed) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-6" style={{ background: 'var(--tempo-bg)' }}>
        <div className="w-20 h-20 rounded-full flex items-center justify-center mb-8" style={{ background: 'var(--tempo-accent-bg)', border: '1px solid rgba(2,132,199,0.25)' }}>
          <CheckCircle className="w-9 h-9" style={{ color: 'var(--tempo-accent)' }} />
        </div>
        <h2 className="text-2xl font-bold mb-2" style={{ color: 'var(--tempo-text)' }}>Have a great day!</h2>
        <p className="text-sm text-center" style={{ color: 'var(--tempo-text-muted)' }}>
          You're all set for {eventData.eventTitle}.
        </p>
      </div>
    );
  }

  return (
    <div
      className="min-h-screen flex flex-col px-6 py-12"
      style={{ background: 'var(--tempo-bg)' }}
    >
      {/* Top bar */}
      <div className="flex justify-end mb-6">
        <UserMenu />
      </div>

      {/* Center content */}
      <div className="flex-1 flex flex-col items-center justify-center">
      {/* Glow orb */}
      <div className="relative mb-10">
        <div
          className="w-28 h-28 rounded-full flex items-center justify-center"
          style={{
            background: 'var(--tempo-accent-bg)',
            border: '1.5px solid rgba(2,132,199,0.3)',
            boxShadow: '0 0 60px rgba(2,132,199,0.12)',
          }}
        >
          <svg width="56" height="56" viewBox="0 0 56 56" fill="none">
            {/* Sun rays */}
            {[0, 45, 90, 135, 180, 225, 270, 315].map((deg) => (
              <line
                key={deg}
                x1="28" y1="10" x2="28" y2="14"
                stroke="var(--tempo-accent)" strokeWidth="2" strokeLinecap="round"
                transform={`rotate(${deg} 28 28)`}
                opacity="0.6"
              />
            ))}
            <circle cx="28" cy="28" r="10" fill="var(--tempo-accent)" fillOpacity="0.15" />
            <circle cx="28" cy="28" r="7" fill="var(--tempo-accent)" />
          </svg>
        </div>
        <div className="absolute inset-0 rounded-full blur-3xl" style={{ background: 'rgba(251,191,36,0.1)' }} />
      </div>

      {/* Greeting */}
      <h1 className="text-3xl font-bold tracking-tight mb-2" style={{ color: 'var(--tempo-text)', letterSpacing: '-0.02em' }}>
        Good Morning
      </h1>
      <p className="text-sm text-center mb-10" style={{ color: 'var(--tempo-text-muted)' }}>
        Time to head out soon
      </p>

      {/* Main card */}
      <div
        className="w-full max-w-sm rounded-3xl p-6 mb-5"
        style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)' }}
      >
        {/* Header row */}
        <div className="flex items-center gap-3 mb-5">
          <div
            className="w-11 h-11 rounded-full flex items-center justify-center"
            style={{ background: 'var(--tempo-accent-bg)' }}
          >
            <Clock className="w-5 h-5" style={{ color: 'var(--tempo-accent)' }} />
          </div>
          <div>
            <p className="text-sm font-semibold" style={{ color: 'var(--tempo-text)' }}>Leave in ~15 minutes</p>
            <p className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>Stay on schedule</p>
          </div>
        </div>

        {/* Time block */}
        <div
          className="rounded-2xl p-4 mb-5"
          style={{ background: 'var(--tempo-accent-bg)', border: '1px solid rgba(2,132,199,0.15)' }}
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-medium" style={{ color: 'var(--tempo-text-dim)' }}>DEPARTURE</span>
            <span className="text-2xl font-bold" style={{ color: 'var(--tempo-accent)', fontVariantNumeric: 'tabular-nums' }}>
              {formatTime(leaveTime)}
            </span>
          </div>
          <div className="flex items-center gap-2 text-xs" style={{ color: 'var(--tempo-text-dim)' }}>
            <span>Home</span>
            <ArrowRight className="w-3 h-3" />
            <span>{eventData.location || 'Destination'}</span>
          </div>
        </div>

        {/* Event summary */}
        <div className="flex items-center justify-between text-xs" style={{ color: 'var(--tempo-text-dim)' }}>
          <span>{eventData.eventTitle}</span>
          <span style={{ color: 'var(--tempo-text-muted)' }}>Arrive {formatTime(arriveTime)}</span>
        </div>

        {/* CTA buttons */}
        <div className="space-y-2.5 mt-5">
          <button
            onClick={() => setDismissed(true)}
            className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95"
            style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
          >
            I'm Ready to Go
          </button>
          <button
            className="w-full py-4 rounded-2xl text-sm font-medium transition-all active:scale-95"
            style={{ background: 'var(--tempo-card-alt)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text-muted)' }}
          >
            Snooze 5 Minutes
          </button>
        </div>
      </div>

      {/* Coffee tip */}
      {routineData.hasBreakfast && (
        <div
          className="flex items-center gap-3 px-5 py-3.5 rounded-2xl"
          style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border)' }}
        >
          <Coffee className="w-4 h-4" style={{ color: 'var(--tempo-amber)' }} />
          <p className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
            Don't forget your coffee!
          </p>
        </div>
      )}
      </div>
    </div>
  );
}
