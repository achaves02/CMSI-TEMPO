import { AlertTriangle, Clock, Navigation, CheckCircle, Coffee, Home, X, Send } from 'lucide-react';
import { useState } from 'react';
import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';
import { UserMenu } from './UserMenu';

export function TrafficNotification() {
  const navigate = useNavigate();
  const { routineData, eventData, commuteData } = useRoutine();
  const [showRoutineOptions, setShowRoutineOptions] = useState(false);
  const [showLateWarning, setShowLateWarning] = useState(false);
  const [selectedOption, setSelectedOption] = useState<string | null>(null);
  const [showConfirmation, setShowConfirmation] = useState(false);

  const [eventHours, eventMinutes] = eventData.startTime.split(':').map(Number);
  const eventTime = eventHours * 60 + eventMinutes;
  const arrivalPreferenceMinutes = parseInt(eventData.arrivalPreference);
  const readyMinutesTotal = parseInt(routineData.readyHours) * 60 + parseInt(routineData.readyMinutes);
  const breakfastMinutes = routineData.hasBreakfast ? parseInt(routineData.breakfastDuration) : 0;
  const arriveTime = eventTime - arrivalPreferenceMinutes;

  // Use real commute data if available, fall back to 60 min
  const commute = commuteData ? commuteData.durationMinutes : 60;
  const trafficDelay = commuteData ? commuteData.trafficDelayMinutes : 15;
  const leaveTime = arriveTime - commute;
  const adjustedLeaveTime = leaveTime - trafficDelay;

  const hasTraffic = commuteData
    ? commuteData.trafficLevel !== 'none'
    : false;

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

  const cardStyle = {
    background: 'var(--tempo-card)',
    border: '1px solid var(--tempo-border)',
    borderRadius: '1rem',
  };

  // --- CONFIRMATION ---
  if (showConfirmation) {
    const msgs: Record<string, { title: string; detail: string }> = {
      'quick-breakfast': { title: 'Breakfast shortened to 15 min', detail: 'Your schedule is updated — you\'ll still arrive on time.' },
      'skip-breakfast':  { title: `Breakfast skipped (+${breakfastMinutes} min)`, detail: 'Extra time gained. Your route is traffic-adjusted.' },
      'coffee-shop':     { title: 'Early departure + coffee stop', detail: `Leave at ${formatTime(adjustedLeaveTime)} · coffee on the way.` },
    };
    const msg = msgs[selectedOption!] ?? { title: 'Routine Updated', detail: 'You\'re on track.' };

    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-6" style={{ background: 'var(--tempo-bg)' }}>
        <div className="w-20 h-20 rounded-full flex items-center justify-center mb-8" style={{ background: 'var(--tempo-green-bg)', border: '1px solid var(--tempo-border-md)' }}>
          <CheckCircle className="w-9 h-9" style={{ color: 'var(--tempo-green)' }} />
        </div>
        <h2 className="text-2xl font-bold mb-2" style={{ color: 'var(--tempo-text)' }}>{msg.title}</h2>
        <p className="text-sm text-center mb-8 max-w-xs" style={{ color: 'var(--tempo-text-muted)' }}>{msg.detail}</p>
        <div className="w-full max-w-sm p-4 rounded-2xl mb-8" style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)' }}>
          <p className="text-xs font-medium mb-1" style={{ color: 'var(--tempo-text-dim)' }}>GUARANTEED ARRIVAL</p>
          <p className="text-2xl font-bold" style={{ color: 'var(--tempo-green)' }}>{formatTime(arriveTime)}</p>
          <p className="text-xs mt-1" style={{ color: 'var(--tempo-text-dim)' }}>{arrivalPreferenceMinutes} min early · {eventData.eventTitle}</p>
        </div>
        <button
          onClick={() => navigate('/timeline')}
          className="w-full max-w-sm py-4 rounded-2xl font-semibold text-sm active:scale-95"
          style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
        >
          View Updated Timeline
        </button>
      </div>
    );
  }

  // --- LATE WARNING ---
  if (showLateWarning) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-6" style={{ background: 'var(--tempo-bg)' }}>
        <div className="w-20 h-20 rounded-full flex items-center justify-center mb-8 animate-pulse" style={{ background: 'var(--tempo-red-bg)', border: '1px solid rgba(248,113,113,0.3)' }}>
          <AlertTriangle className="w-9 h-9" style={{ color: 'var(--tempo-red)' }} />
        </div>
        <h2 className="text-2xl font-bold mb-2" style={{ color: 'var(--tempo-text)' }}>Running Late!</h2>
        <p className="text-sm text-center mb-8 max-w-xs" style={{ color: 'var(--tempo-text-muted)' }}>
          Snoozing will make you ~10 minutes late to {eventData.eventTitle}.
        </p>
        <div className="w-full max-w-sm rounded-2xl p-5 mb-4" style={{ background: 'var(--tempo-card)', border: '1px solid rgba(248,113,113,0.2)' }}>
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>Expected</p>
              <p className="text-xl font-bold line-through" style={{ color: 'var(--tempo-text-dim)' }}>{formatTime(arriveTime)}</p>
            </div>
            <span style={{ color: 'var(--tempo-border-md)', fontSize: '1.5rem' }}>→</span>
            <div>
              <p className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>New Arrival</p>
              <p className="text-xl font-bold" style={{ color: 'var(--tempo-red)' }}>{formatTime(arriveTime + 10)}</p>
            </div>
          </div>
        </div>
        <div className="w-full max-w-sm rounded-2xl p-4 mb-6" style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border)' }}>
          <p className="text-xs font-medium mb-2" style={{ color: 'var(--tempo-text-muted)' }}>Send a quick heads-up?</p>
          <button className="w-full py-3 rounded-xl text-sm font-medium flex items-center justify-center gap-2 active:scale-95" style={{ background: 'var(--tempo-blue-bg)', color: 'var(--tempo-blue)', border: '1px solid rgba(96,165,250,0.2)' }}>
            <Send className="w-4 h-4" /> Send Late Notification
          </button>
        </div>
        <button onClick={() => setShowLateWarning(false)} className="w-full max-w-sm py-4 rounded-2xl text-sm font-medium active:scale-95" style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text-muted)' }}>
          Cancel
        </button>
      </div>
    );
  }

  // --- ROUTINE OPTIONS ---
  if (showRoutineOptions) {
    const options = [
      ...(routineData.hasBreakfast ? [{
        key: 'quick-breakfast',
        icon: <Coffee className="w-5 h-5" style={{ color: 'var(--tempo-amber)' }} />,
        iconBg: 'var(--tempo-amber-bg)',
        title: 'Shorten Breakfast',
        desc: `Cut breakfast from ${breakfastMinutes} min → 15 min`,
        detail: `Leave at ${formatTime(adjustedLeaveTime)} · saves ${breakfastMinutes - 15} min`,
      }] : []),
      ...(routineData.hasBreakfast ? [{
        key: 'skip-breakfast',
        icon: <X className="w-5 h-5" style={{ color: 'var(--tempo-text-muted)' }} />,
        iconBg: 'var(--tempo-card-alt)',
        title: 'Skip Breakfast',
        desc: 'No breakfast at home today',
        detail: `Gain ${breakfastMinutes} minutes in your schedule`,
      }] : []),
      {
        key: 'coffee-shop',
        icon: <Home className="w-5 h-5" style={{ color: 'var(--tempo-green)' }} />,
        iconBg: 'var(--tempo-green-bg)',
        title: 'Leave Early + Coffee Stop',
        desc: 'Head out now, grab breakfast on the way',
        detail: `Leave ${formatTime(adjustedLeaveTime)} · coffee stop at ${formatTime(adjustedLeaveTime + 15)}`,
      },
    ];

    return (
      <div className="min-h-screen flex flex-col" style={{ background: 'var(--tempo-bg)' }}>
        <div className="px-6 pt-12 pb-6" style={{ borderBottom: '1px solid var(--tempo-border)' }}>
          <div className="flex items-center justify-between mb-2">
            <h1 className="text-2xl font-bold" style={{ color: 'var(--tempo-text)' }}>Adjust Routine</h1>
            <button onClick={() => setShowRoutineOptions(false)} style={{ color: 'var(--tempo-text-muted)' }}>
              <X className="w-5 h-5" />
            </button>
          </div>
          <p className="text-sm" style={{ color: 'var(--tempo-text-muted)' }}>Traffic adds {trafficDelay} min — pick an option to stay on time:</p>
        </div>

        <div className="flex-1 px-6 py-6 space-y-3 overflow-y-auto">
          {options.map((opt) => {
            const isSelected = selectedOption === opt.key;
            return (
              <button
                key={opt.key}
                onClick={() => setSelectedOption(opt.key)}
                className="w-full text-left rounded-2xl p-5 transition-all active:scale-98"
                style={{
                  background: isSelected ? 'var(--tempo-accent-bg)' : 'var(--tempo-card)',
                  border: `1.5px solid ${isSelected ? 'var(--tempo-accent)' : 'var(--tempo-border)'}`,
                }}
              >
                <div className="flex items-start gap-4">
                  <div className="w-11 h-11 rounded-full flex items-center justify-center flex-shrink-0" style={{ background: opt.iconBg }}>
                    {opt.icon}
                  </div>
                  <div className="flex-1">
                    <p className="font-semibold text-sm mb-1" style={{ color: isSelected ? 'var(--tempo-accent)' : 'var(--tempo-text)' }}>
                      {opt.title}
                    </p>
                    <p className="text-xs mb-2" style={{ color: 'var(--tempo-text-muted)' }}>{opt.desc}</p>
                    <p className="text-xs px-3 py-1.5 rounded-lg inline-block" style={{ background: isSelected ? 'rgba(190,242,100,0.15)' : 'var(--tempo-card-alt)', color: isSelected ? 'var(--tempo-accent)' : 'var(--tempo-text-dim)' }}>
                      {opt.detail}
                    </p>
                  </div>
                </div>
              </button>
            );
          })}

          <div className="rounded-2xl p-4 flex items-start gap-3" style={{ background: 'var(--tempo-blue-bg)', border: '1px solid rgba(96,165,250,0.15)' }}>
            <CheckCircle className="w-4 h-4 mt-0.5 flex-shrink-0" style={{ color: 'var(--tempo-blue)' }} />
            <p className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
              All options guarantee arrival at {formatTime(arriveTime)} ({arrivalPreferenceMinutes} min early)
            </p>
          </div>
        </div>

        <div className="px-6 pb-8 pt-4" style={{ borderTop: '1px solid var(--tempo-border)' }}>
          <button
            onClick={() => { if (selectedOption) { localStorage.setItem('routineAdjustment', selectedOption); setShowConfirmation(true); } }}
            disabled={!selectedOption}
            className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95"
            style={{ background: selectedOption ? 'var(--tempo-accent)' : 'var(--tempo-card)', color: selectedOption ? '#ffffff' : 'var(--tempo-text-dim)', border: selectedOption ? 'none' : '1px solid var(--tempo-border)' }}
          >
            Confirm & Update Routine
          </button>
        </div>
      </div>
    );
  }

  // --- MAIN NOTIFICATION ---
  return (
    <div className="min-h-screen flex flex-col" style={{ background: 'var(--tempo-bg)' }}>
      {/* Header */}
      <div className="px-6 pt-12 pb-4" style={{ borderBottom: '1px solid var(--tempo-border)' }}>
        <div className="flex items-center justify-between">
          <button onClick={() => navigate('/timeline')} style={{ color: 'var(--tempo-text-muted)' }}>
            <X className="w-5 h-5" />
          </button>
          <h1 className="text-xl font-bold" style={{ color: 'var(--tempo-text)' }}>Traffic & Route</h1>
          <UserMenu />
        </div>
      </div>

      <div className="flex-1 px-6 py-6 space-y-4 overflow-y-auto">
        {/* Route info card — always shown */}
        <div className="rounded-2xl p-5 space-y-3" style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border)' }}>
          <div className="flex items-center gap-3">
            <Navigation className="w-4 h-4" style={{ color: 'var(--tempo-blue)' }} />
            <p className="text-sm font-semibold" style={{ color: 'var(--tempo-text)' }}>Route to {eventData.location || 'LMU'}</p>
          </div>
          <p className="text-sm" style={{ color: 'var(--tempo-text-muted)' }}>
            {commuteData ? commuteData.summary : 'Fetching live traffic data...'}
          </p>
          {commuteData && (
            <div className="flex gap-3 text-xs" style={{ color: 'var(--tempo-text-dim)' }}>
              <span>{commuteData.durationMinutes} min drive</span>
              {trafficDelay > 0 && <span style={{ color: 'var(--tempo-amber)' }}>+{trafficDelay} min delay</span>}
              <span>Arrive {formatTime(arriveTime)}</span>
            </div>
          )}
        </div>

        {hasTraffic ? (
          /* Traffic alert card */
          <div className="rounded-2xl overflow-hidden" style={{ border: '1.5px solid rgba(248,113,113,0.25)' }}>
            {/* Alert banner */}
            <div className="px-5 py-4 flex items-center gap-4" style={{ background: 'rgba(248,113,113,0.12)' }}>
              <div className="w-11 h-11 rounded-full flex items-center justify-center flex-shrink-0" style={{ background: 'var(--tempo-red-bg)', border: '1px solid rgba(248,113,113,0.3)' }}>
                <AlertTriangle className="w-5 h-5" style={{ color: 'var(--tempo-red)' }} />
              </div>
              <div className="flex-1">
                <p className="font-semibold text-sm" style={{ color: 'var(--tempo-text)' }}>
                  {commuteData?.trafficLevel === 'heavy' ? 'Heavy Traffic Alert' : 'Traffic Delay Detected'}
                </p>
                <p className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>Detected just now · leave earlier to stay on time</p>
              </div>
            </div>

            {/* Departure time change */}
            <div className="px-5 py-4" style={{ background: 'var(--tempo-card)' }}>
              <div className="rounded-xl p-4 flex items-center justify-between" style={{ background: 'var(--tempo-card-alt)', border: '1px solid var(--tempo-border-md)' }}>
                <div className="flex items-center gap-3">
                  <Clock className="w-4 h-4" style={{ color: 'var(--tempo-amber)' }} />
                  <div>
                    <p className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>Without traffic</p>
                    <p className="font-semibold" style={{ color: 'var(--tempo-text-dim)' }}>{formatTime(leaveTime + trafficDelay)}</p>
                  </div>
                </div>
                <span style={{ color: 'var(--tempo-text-dim)', fontSize: '1.2rem' }}>→</span>
                <div>
                  <p className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>Leave by</p>
                  <p className="font-semibold" style={{ color: 'var(--tempo-amber)' }}>{formatTime(leaveTime)}</p>
                </div>
              </div>
            </div>

            {/* Actions */}
            <div className="px-5 pb-5 space-y-2" style={{ background: 'var(--tempo-card)' }}>
              <button onClick={() => setShowRoutineOptions(true)} className="w-full py-3.5 rounded-xl text-sm font-semibold active:scale-95" style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}>
                Adjust My Routine
              </button>
              <button onClick={() => setShowLateWarning(true)} className="w-full py-3.5 rounded-xl text-sm font-medium active:scale-95" style={{ background: 'var(--tempo-card-alt)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text-muted)' }}>
                Snooze 10 min
              </button>
            </div>
          </div>
        ) : (
          /* Clear roads card */
          <div className="rounded-2xl p-5 flex items-start gap-4" style={{ background: 'var(--tempo-green-bg)', border: '1px solid rgba(34,197,94,0.2)' }}>
            <div className="w-11 h-11 rounded-full flex items-center justify-center flex-shrink-0" style={{ background: 'rgba(34,197,94,0.15)', border: '1px solid rgba(34,197,94,0.3)' }}>
              <CheckCircle className="w-5 h-5" style={{ color: 'var(--tempo-green)' }} />
            </div>
            <div>
              <p className="font-semibold text-sm mb-1" style={{ color: 'var(--tempo-text)' }}>Roads are clear</p>
              <p className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
                {commuteData
                  ? `Your original schedule is on track. Leave by ${formatTime(leaveTime)} to arrive ${arrivalPreferenceMinutes > 0 ? `${arrivalPreferenceMinutes} min early` : 'on time'}.`
                  : 'No significant delays on your route to LMU.'}
              </p>
            </div>
          </div>
        )}

        {/* Past notification */}
        <div className="rounded-2xl p-5 opacity-40" style={cardStyle}>
          <div className="flex items-start gap-3">
            <div className="w-9 h-9 rounded-full flex items-center justify-center flex-shrink-0" style={{ background: 'var(--tempo-green-bg)' }}>
              <CheckCircle className="w-4 h-4" style={{ color: 'var(--tempo-green)' }} />
            </div>
            <div>
              <p className="text-sm font-medium" style={{ color: 'var(--tempo-text)' }}>Morning Routine Set</p>
              <p className="text-xs mt-0.5" style={{ color: 'var(--tempo-text-dim)' }}>Earlier today</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
