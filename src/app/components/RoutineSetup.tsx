import { useState, useEffect } from 'react';
import { Clock, Coffee, Check, Sparkles, ArrowLeft, ChevronRight, Loader2, AlertCircle, MapPin, Bell, Navigation } from 'lucide-react';
import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';
import { parseRoutineWithAI, type ParsedActivity } from '../services/aiRoutineParser';
import { UserMenu } from './UserMenu';
import { Geolocation } from '@capacitor/geolocation';
import { reverseGeocode } from '../services/trafficService';

function ProgressBar({ step, total }: { step: number; total: number }) {
  return (
    <div className="flex gap-1.5 px-6 pt-4">
      {Array.from({ length: total }).map((_, i) => (
        <div
          key={i}
          className="h-1 flex-1 rounded-full transition-all duration-300"
          style={{ background: i < step ? 'var(--tempo-accent)' : 'var(--tempo-border-md)' }}
        />
      ))}
    </div>
  );
}

function Card({ children }: { children: React.ReactNode }) {
  return (
    <div className="rounded-2xl p-5" style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border)' }}>
      {children}
    </div>
  );
}

function SectionLabel({ icon, label }: { icon: React.ReactNode; label: string }) {
  return (
    <div className="flex items-center gap-3 mb-4">
      <div className="w-9 h-9 rounded-full flex items-center justify-center" style={{ background: 'var(--tempo-accent-bg)' }}>
        {icon}
      </div>
      <span className="font-medium text-sm" style={{ color: 'var(--tempo-text)' }}>{label}</span>
    </div>
  );
}

function ActivityChip({ activity }: { activity: ParsedActivity }) {
  return (
    <div
      className="flex items-center gap-2 px-3 py-2 rounded-xl text-xs font-medium"
      style={{ background: 'var(--tempo-accent-bg)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text)' }}
    >
      <span>{activity.emoji}</span>
      <span>{activity.name}</span>
      <span style={{ color: 'var(--tempo-accent)', fontWeight: 700 }}>{activity.duration}m</span>
    </div>
  );
}

export function RoutineSetup() {
  const navigate = useNavigate();
  const { routineData, setRoutineData, setParsedActivities, arrivalBuffer, setArrivalBuffer, homeAddress, setHomeAddress } = useRoutine();

  const [hasBreakfast, setHasBreakfast] = useState(routineData.hasBreakfast);
  const [breakfastDuration, setBreakfastDuration] = useState(routineData.breakfastDuration);
  const [readyHours, setReadyHours] = useState(routineData.readyHours);
  const [readyMinutes, setReadyMinutes] = useState(routineData.readyMinutes);
  const [morningRoutine, setMorningRoutine] = useState(routineData.morningRoutine);

  const [localHomeAddress, setLocalHomeAddress] = useState(homeAddress);
  const [gpsLoading, setGpsLoading] = useState(false);
  const [gpsError, setGpsError] = useState('');
  const [aiState, setAiState] = useState<'idle' | 'loading' | 'done' | 'error'>('idle');
  const [parsedPreview, setParsedPreview] = useState<ParsedActivity[]>([]);
  const [aiSummary, setAiSummary] = useState('');
  const [aiError, setAiError] = useState('');

  useEffect(() => {
    setHasBreakfast(routineData.hasBreakfast);
    setBreakfastDuration(routineData.breakfastDuration);
    setReadyHours(routineData.readyHours);
    setReadyMinutes(routineData.readyMinutes);
    setMorningRoutine(routineData.morningRoutine);
  }, [routineData]);

  const inputStyle = {
    background: 'var(--tempo-card-alt)',
    border: '1px solid var(--tempo-border-md)',
    color: 'var(--tempo-text)',
    borderRadius: '0.875rem',
  };

  const detectLocation = async () => {
    setGpsLoading(true);
    setGpsError('');
    try {
      const { coords } = await Geolocation.getCurrentPosition({ enableHighAccuracy: true, timeout: 10000 });
      const address = await reverseGeocode(coords.longitude, coords.latitude);
      setLocalHomeAddress(address);
    } catch (err) {
      setGpsError('Could not detect location. Enter manually.');
    } finally {
      setGpsLoading(false);
    }
  };

  const handleContinue = async () => {
    setRoutineData({ hasBreakfast, breakfastDuration, readyHours, readyMinutes, morningRoutine });
    setHomeAddress(localHomeAddress);

    if (!morningRoutine.trim()) {
      // No routine text — skip AI, go straight to schedule
      setParsedActivities([]);
      navigate('/schedule');
      return;
    }

    setAiState('loading');
    try {
      const result = await parseRoutineWithAI(morningRoutine);
      setParsedPreview(result.activities);
      setAiSummary(result.summary);
      setParsedActivities(result.activities);
      setAiState('done');
    } catch (err) {
      setAiError(err instanceof Error ? err.message : String(err));
      setAiState('error');
    }
  };

  const handleConfirm = () => {
    navigate('/schedule');
  };

  // --- AI loading screen ---
  if (aiState === 'loading') {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-6" style={{ background: 'var(--tempo-bg)' }}>
        <div
          className="w-20 h-20 rounded-full flex items-center justify-center mb-6"
          style={{ background: 'var(--tempo-accent-bg)', border: '1px solid var(--tempo-border-md)' }}
        >
          <Loader2 className="w-9 h-9 animate-spin" style={{ color: 'var(--tempo-accent)' }} />
        </div>
        <h2 className="text-xl font-bold mb-2" style={{ color: 'var(--tempo-text)' }}>Analyzing your routine...</h2>
        <p className="text-sm text-center" style={{ color: 'var(--tempo-text-muted)' }}>
          AI is reading your morning habits and extracting time estimates
        </p>
      </div>
    );
  }

  // --- AI results screen ---
  if (aiState === 'done') {
    return (
      <div className="min-h-screen flex flex-col" style={{ background: 'var(--tempo-bg)' }}>
        <div className="px-6 pt-12 pb-6" style={{ borderBottom: '1px solid var(--tempo-border)' }}>
          <div className="flex items-center gap-2 mb-5">
            <Sparkles className="w-5 h-5" style={{ color: 'var(--tempo-accent)' }} />
            <span className="font-semibold" style={{ color: 'var(--tempo-text)' }}>AI Analysis Complete</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight" style={{ color: 'var(--tempo-text)' }}>Your Routine</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--tempo-text-muted)' }}>{aiSummary}</p>
        </div>

        <div className="flex-1 px-6 py-6 space-y-4 overflow-y-auto">
          {parsedPreview.length > 0 ? (
            <Card>
              <SectionLabel
                icon={<Sparkles className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />}
                label="Detected Activities"
              />
              <div className="flex flex-wrap gap-2">
                {parsedPreview.map((a, i) => <ActivityChip key={i} activity={a} />)}
              </div>
              <div
                className="mt-4 rounded-xl p-3 flex items-center gap-2"
                style={{ background: 'var(--tempo-accent-bg)' }}
              >
                <Clock className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--tempo-accent)' }} />
                <span className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
                  Activities add up to{' '}
                  <strong style={{ color: 'var(--tempo-text)' }}>
                    {parsedPreview.reduce((s, a) => s + a.duration, 0)} minutes
                  </strong>{' '}of morning time
                </span>
              </div>
            </Card>
          ) : (
            <Card>
              <div className="flex items-start gap-3">
                <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" style={{ color: 'var(--tempo-amber)' }} />
                <div>
                  <p className="text-sm font-medium mb-1" style={{ color: 'var(--tempo-text)' }}>No timed activities found</p>
                  <p className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
                    Try phrases like "10 minutes to shower" or "spend 15 minutes getting dressed." Your overall get-ready time will still be used.
                  </p>
                </div>
              </div>
            </Card>
          )}

          <Card>
            <SectionLabel
              icon={<Clock className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />}
              label="Saved Preferences"
            />
            <div className="space-y-2 text-sm" style={{ color: 'var(--tempo-text-muted)' }}>
              <div className="flex justify-between">
                <span>Breakfast</span>
                <span style={{ color: 'var(--tempo-text)' }}>
                  {hasBreakfast ? `${breakfastDuration} min` : 'Skipped'}
                </span>
              </div>
              <div className="flex justify-between">
                <span>Get ready</span>
                <span style={{ color: 'var(--tempo-text)' }}>
                  {readyHours}h {readyMinutes}m
                </span>
              </div>
            </div>
          </Card>
        </div>

        <div className="px-6 pb-8 pt-4 space-y-3" style={{ borderTop: '1px solid var(--tempo-border)' }}>
          <button
            onClick={handleConfirm}
            className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95 flex items-center justify-center gap-2"
            style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
          >
            <Check className="w-4 h-4" /> Looks good — view my schedule
          </button>
          <button
            onClick={() => setAiState('idle')}
            className="w-full py-3 rounded-2xl text-sm font-medium transition-all active:scale-95"
            style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text-muted)' }}
          >
            Edit routine
          </button>
        </div>
      </div>
    );
  }

  // --- Error screen ---
  if (aiState === 'error') {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-6" style={{ background: 'var(--tempo-bg)' }}>
        <AlertCircle className="w-12 h-12 mb-4" style={{ color: 'var(--tempo-red)' }} />
        <h2 className="text-xl font-bold mb-2" style={{ color: 'var(--tempo-text)' }}>Analysis failed</h2>
        <p className="text-sm text-center mb-2" style={{ color: 'var(--tempo-text-muted)' }}>
          Something went wrong. Your preferences were saved — you can still continue.
        </p>
        {aiError && (
          <p className="text-xs text-center mb-6 px-4 font-mono" style={{ color: 'var(--tempo-red)' }}>
            {aiError}
          </p>
        )}
        <button
          onClick={() => { setParsedActivities([]); navigate('/schedule'); }}
          className="w-full py-4 rounded-2xl font-semibold text-sm"
          style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
        >
          Continue anyway
        </button>
      </div>
    );
  }

  // --- Main setup form ---
  return (
    <div className="min-h-screen flex flex-col" style={{ background: 'var(--tempo-bg)' }}>
      {/* Header */}
      <div className="px-6 pt-12 pb-6" style={{ borderBottom: '1px solid var(--tempo-border)' }}>
        <div className="flex items-center justify-between mb-5">
          <button
            onClick={() => navigate('/welcome')}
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
            <h1 className="text-2xl font-bold tracking-tight" style={{ color: 'var(--tempo-text)' }}>
              Your Preferences
            </h1>
            <p className="text-sm mt-1" style={{ color: 'var(--tempo-text-muted)' }}>
              Tell us about your morning habits
            </p>
          </div>
          <span className="text-xs px-2.5 py-1 rounded-full" style={{ background: 'var(--tempo-accent-bg)', color: 'var(--tempo-accent)' }}>
            Step 1 of 2
          </span>
        </div>
      </div>

      <ProgressBar step={1} total={2} />

      {/* Content */}
      <div className="flex-1 px-6 py-6 space-y-4 overflow-y-auto">

        {/* Breakfast */}
        <Card>
          <SectionLabel
            icon={<Coffee className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />}
            label="Do you have breakfast?"
          />
          <div className="flex gap-2 mb-4">
            {(['Yes', 'No'] as const).map((opt) => {
              const active = opt === 'Yes' ? hasBreakfast : !hasBreakfast;
              return (
                <button
                  key={opt}
                  onClick={() => setHasBreakfast(opt === 'Yes')}
                  className="flex-1 py-3 rounded-xl text-sm font-medium transition-all active:scale-95"
                  style={{
                    background: active ? 'var(--tempo-accent)' : 'var(--tempo-card-alt)',
                    color: active ? '#ffffff' : 'var(--tempo-text-muted)',
                    border: `1px solid ${active ? 'var(--tempo-accent)' : 'var(--tempo-border-md)'}`,
                  }}
                >
                  {opt}
                </button>
              );
            })}
          </div>

          {hasBreakfast && (
            <div style={{ borderTop: '1px solid var(--tempo-border)' }} className="pt-4">
              <label className="block text-xs mb-2" style={{ color: 'var(--tempo-text-muted)' }}>
                How long does breakfast take?
              </label>
              <div className="flex items-center gap-3">
                <input
                  type="number"
                  min="0" max="60" step="5"
                  value={breakfastDuration}
                  onChange={(e) => setBreakfastDuration(e.target.value)}
                  className="flex-1 px-4 py-3 text-lg font-semibold text-center focus:outline-none transition-all"
                  style={inputStyle}
                />
                <span className="text-sm" style={{ color: 'var(--tempo-text-muted)' }}>minutes</span>
              </div>
            </div>
          )}
        </Card>

        {/* Getting Ready */}
        <Card>
          <SectionLabel
            icon={<Clock className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />}
            label="How long to get ready?"
          />
          <p className="text-xs mb-4" style={{ color: 'var(--tempo-text-dim)' }}>
            Shower, getting dressed, and any preparations
          </p>
          <div className="flex items-center gap-3">
            <div className="flex-1 space-y-1">
              <input
                type="number"
                min="0" max="5"
                value={readyHours}
                onChange={(e) => setReadyHours(e.target.value)}
                className="w-full px-4 py-3 text-lg font-semibold text-center focus:outline-none"
                style={inputStyle}
              />
              <span className="block text-xs text-center" style={{ color: 'var(--tempo-text-dim)' }}>hours</span>
            </div>
            <span className="text-xl pb-5" style={{ color: 'var(--tempo-text-dim)' }}>:</span>
            <div className="flex-1 space-y-1">
              <input
                type="number"
                min="0" max="59" step="5"
                value={readyMinutes}
                onChange={(e) => setReadyMinutes(e.target.value)}
                className="w-full px-4 py-3 text-lg font-semibold text-center focus:outline-none"
                style={inputStyle}
              />
              <span className="block text-xs text-center" style={{ color: 'var(--tempo-text-dim)' }}>minutes</span>
            </div>
          </div>
        </Card>

        {/* Home Address */}
        <Card>
          <SectionLabel
            icon={<MapPin className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />}
            label="Where are you commuting from?"
          />
          <p className="text-xs mb-3" style={{ color: 'var(--tempo-text-dim)' }}>
            Used to calculate your real commute time and traffic conditions.
          </p>
          <div className="flex gap-2 mb-2">
            <input
              type="text"
              value={localHomeAddress}
              onChange={(e) => setLocalHomeAddress(e.target.value)}
              placeholder="e.g. 123 Main St, Los Angeles, CA"
              className="flex-1 px-4 py-3 text-sm focus:outline-none"
              style={inputStyle}
            />
            <button
              type="button"
              onClick={detectLocation}
              disabled={gpsLoading}
              className="px-4 py-3 rounded-2xl flex items-center gap-1.5 text-xs font-medium active:scale-95 transition-all flex-shrink-0"
              style={{ background: 'var(--tempo-accent)', color: '#ffffff', opacity: gpsLoading ? 0.7 : 1 }}
            >
              {gpsLoading
                ? <Loader2 className="w-4 h-4 animate-spin" />
                : <Navigation className="w-4 h-4" />}
              {gpsLoading ? '' : 'Use GPS'}
            </button>
          </div>
          {gpsError && <p className="text-xs mt-1" style={{ color: 'var(--tempo-red)' }}>{gpsError}</p>}
        </Card>

        {/* Arrival Preference */}
        <Card>
          <SectionLabel
            icon={<Bell className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />}
            label="How early do you like to arrive?"
          />
          <p className="text-xs mb-3" style={{ color: 'var(--tempo-text-dim)' }}>
            Applied to all your commitments automatically.
          </p>
          <div className="flex gap-2 flex-wrap">
            {[
              { label: 'On time', value: '0' },
              { label: '5 min early', value: '5' },
              { label: '10 min early', value: '10' },
              { label: '15 min early', value: '15' },
              { label: '30 min early', value: '30' },
            ].map(({ label, value }) => {
              const active = arrivalBuffer === value;
              return (
                <button
                  key={value}
                  onClick={() => setArrivalBuffer(value)}
                  className="px-3 py-2 rounded-xl text-xs font-medium transition-all active:scale-95"
                  style={{
                    background: active ? 'var(--tempo-accent)' : 'var(--tempo-card-alt)',
                    color: active ? '#ffffff' : 'var(--tempo-text-muted)',
                    border: `1px solid ${active ? 'var(--tempo-accent)' : 'var(--tempo-border-md)'}`,
                  }}
                >
                  {label}
                </button>
              );
            })}
          </div>
        </Card>

        {/* Morning Routine Description */}
        <Card>
          <SectionLabel
            icon={<Sparkles className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />}
            label="Describe your morning routine"
          />
          <p className="text-xs mb-3" style={{ color: 'var(--tempo-text-dim)' }}>
            Optional — AI will extract specific activities and their durations automatically.
          </p>
          <textarea
            value={morningRoutine}
            onChange={(e) => setMorningRoutine(e.target.value)}
            placeholder="e.g. I snooze for 10 minutes, shower for 15 minutes, spend 10 minutes checking my phone, then get dressed for 20 minutes..."
            rows={5}
            className="w-full px-4 py-3 text-sm focus:outline-none resize-none transition-all"
            style={{ ...inputStyle, lineHeight: '1.6' }}
          />
          <div className="flex items-center gap-2 mt-2">
            <Sparkles className="w-3 h-3" style={{ color: 'var(--tempo-accent)' }} />
            <span className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>
              Phrases like "10 minutes to shower" are parsed automatically
            </span>
          </div>
        </Card>
      </div>

      {/* CTA */}
      <div className="px-6 pb-8 pt-4" style={{ borderTop: '1px solid var(--tempo-border)' }}>
        <button
          onClick={handleContinue}
          className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95 flex items-center justify-center gap-2"
          style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
        >
          <span>Continue</span>
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
