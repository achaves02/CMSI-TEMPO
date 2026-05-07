import { useState, useEffect } from 'react';
import { MapPin, Clock, Calendar, Bell, Check, Plus, Edit, ArrowRight, ArrowLeft, ChevronRight } from 'lucide-react';
import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';
import { UserMenu } from './UserMenu';

function Card({ children }: { children: React.ReactNode }) {
  return (
    <div className="rounded-2xl p-5" style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border)' }}>
      {children}
    </div>
  );
}

function SectionLabel({ icon, label }: { icon: React.ReactNode; label: string }) {
  return (
    <div className="flex items-center gap-3 mb-3">
      <div className="w-9 h-9 rounded-full flex items-center justify-center" style={{ background: 'var(--tempo-accent-bg)' }}>
        {icon}
      </div>
      <span className="font-medium text-sm" style={{ color: 'var(--tempo-text)' }}>{label}</span>
    </div>
  );
}

export function CalendarEvent() {
  const navigate = useNavigate();
  const { eventData, setEventData } = useRoutine();
  const [eventTitle, setEventTitle] = useState(eventData.eventTitle);
  const [location, setLocation] = useState(eventData.location);
  const [startTime, setStartTime] = useState(eventData.startTime);
  const [arrivalPreference, setArrivalPreference] = useState(eventData.arrivalPreference);
  const [showConfirmation, setShowConfirmation] = useState(false);

  useEffect(() => {
    setEventTitle(eventData.eventTitle);
    setLocation(eventData.location);
    setStartTime(eventData.startTime);
    setArrivalPreference(eventData.arrivalPreference);
  }, [eventData]);

  const handleSave = () => {
    setEventData({ eventTitle, location, startTime, arrivalPreference });
    setShowConfirmation(true);
  };

  const inputStyle = {
    background: 'var(--tempo-card-alt)',
    border: '1px solid var(--tempo-border-md)',
    color: 'var(--tempo-text)',
    borderRadius: '0.875rem',
    width: '100%',
    padding: '0.75rem 1rem',
    fontSize: '0.875rem',
  } as React.CSSProperties;

  if (showConfirmation) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-6" style={{ background: 'var(--tempo-bg)' }}>
        {/* Success icon */}
        <div
          className="w-20 h-20 rounded-full flex items-center justify-center mb-8"
          style={{ background: 'var(--tempo-green-bg)', border: '1px solid var(--tempo-border-md)' }}
        >
          <Check className="w-9 h-9" style={{ color: 'var(--tempo-green)' }} />
        </div>

        <h2 className="text-2xl font-bold tracking-tight mb-2" style={{ color: 'var(--tempo-text)' }}>Event Saved</h2>
        <p className="text-sm text-center mb-10" style={{ color: 'var(--tempo-text-muted)' }}>
          {eventTitle} · {startTime}
        </p>

        <div className="w-full space-y-3">
          <button
            onClick={() => { setShowConfirmation(false); setEventTitle(''); setLocation(''); setStartTime('09:00'); setArrivalPreference('5'); }}
            className="w-full py-4 rounded-2xl text-sm font-medium transition-all active:scale-95 flex items-center justify-center gap-2"
            style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text)' }}
          >
            <Plus className="w-4 h-4" /> Add Another Event
          </button>
          <button
            onClick={() => setShowConfirmation(false)}
            className="w-full py-4 rounded-2xl text-sm font-medium transition-all active:scale-95 flex items-center justify-center gap-2"
            style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text-muted)' }}
          >
            <Edit className="w-4 h-4" /> Edit Event
          </button>
          <button
            onClick={() => navigate('/timeline')}
            className="w-full py-4 rounded-2xl text-sm font-semibold transition-all active:scale-95 flex items-center justify-center gap-2"
            style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
          >
            View Timeline <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col" style={{ background: 'var(--tempo-bg)' }}>
      {/* Header */}
      <div className="px-6 pt-12 pb-6" style={{ borderBottom: '1px solid var(--tempo-border)' }}>
        <div className="flex items-center justify-between mb-5">
          <button
            onClick={() => navigate('/setup')}
            className="flex items-center gap-2 transition-opacity active:opacity-60"
            style={{ color: 'var(--tempo-text-muted)' }}
          >
            <ArrowLeft className="w-4 h-4" />
            <span className="text-sm">Back</span>
          </button>
          <UserMenu />
        </div>
        <div className="flex items-end justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight" style={{ color: 'var(--tempo-text)' }}>Your Event</h1>
            <p className="text-sm mt-1" style={{ color: 'var(--tempo-text-muted)' }}>What are you heading to?</p>
          </div>
          <span className="text-xs px-2.5 py-1 rounded-full" style={{ background: 'var(--tempo-accent-bg)', color: 'var(--tempo-accent)' }}>
            Step 2 of 2
          </span>
        </div>
      </div>

      {/* Progress */}
      <div className="flex gap-1.5 px-6 pt-4">
        {[0, 1].map((i) => (
          <div key={i} className="h-1 flex-1 rounded-full" style={{ background: 'var(--tempo-accent)' }} />
        ))}
      </div>

      {/* Content */}
      <div className="flex-1 px-6 py-6 space-y-4 overflow-y-auto">
        {/* Title */}
        <Card>
          <SectionLabel icon={<Calendar className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />} label="Event Title" />
          <input
            type="text"
            value={eventTitle}
            onChange={(e) => setEventTitle(e.target.value)}
            placeholder="e.g. Calculus Lecture"
            className="focus:outline-none"
            style={inputStyle}
          />
        </Card>

        {/* Location */}
        <Card>
          <SectionLabel icon={<MapPin className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />} label="Location" />
          <input
            type="text"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="e.g. Seaver Science Center"
            className="focus:outline-none"
            style={inputStyle}
          />
        </Card>

        {/* Start Time */}
        <Card>
          <SectionLabel icon={<Clock className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />} label="Start Time" />
          <input
            type="time"
            value={startTime}
            onChange={(e) => setStartTime(e.target.value)}
            className="focus:outline-none"
            style={{ ...inputStyle, colorScheme: 'light' }}
          />
        </Card>

        {/* Arrival Preference */}
        <Card>
          <SectionLabel icon={<Bell className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />} label="Arrival Buffer" />
          <select
            value={arrivalPreference}
            onChange={(e) => setArrivalPreference(e.target.value)}
            className="focus:outline-none"
            style={{ ...inputStyle, colorScheme: 'light' }}
          >
            <option value="0">On time</option>
            <option value="5">5 minutes early</option>
            <option value="10">10 minutes early</option>
            <option value="15">15 minutes early</option>
            <option value="30">30 minutes early</option>
          </select>
        </Card>

        {/* Summary pill */}
        {eventTitle && (
          <div
            className="rounded-2xl p-4 flex items-center gap-3"
            style={{ background: 'var(--tempo-accent-bg)', border: '1px solid var(--tempo-border-md)' }}
          >
            <div className="w-8 h-8 rounded-full flex items-center justify-center" style={{ background: 'var(--tempo-accent)' }}>
              <Clock className="w-4 h-4 text-white" />
            </div>
            <div>
              <p className="text-sm font-semibold" style={{ color: 'var(--tempo-text)' }}>{eventTitle}</p>
              <p className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
                {startTime}{location ? ` · ${location}` : ''}{arrivalPreference !== '0' ? ` · ${arrivalPreference} min early` : ''}
              </p>
            </div>
          </div>
        )}
      </div>

      {/* CTA */}
      <div className="px-6 pb-8 pt-4" style={{ borderTop: '1px solid var(--tempo-border)' }}>
        <button
          onClick={handleSave}
          className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95 flex items-center justify-center gap-2"
          style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
        >
          Save Event <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
