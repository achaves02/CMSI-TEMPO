import { Sun, Clock, Home, MapPin, Coffee, AlertTriangle, ArrowLeft, Settings, Navigation } from 'lucide-react';
import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';
import { useState, useEffect, useRef } from 'react';
import { UserMenu } from './UserMenu';
import { getCommuteToLMU, type CommuteResult } from '../services/trafficService';
import { scheduleRoutineNotifications, scheduleTrafficAlert } from '../services/notificationService';

interface TimelineItem {
  icon: React.ReactNode;
  title: string;
  time: string;
  description: string;
  accentColor: string;
  isCompleted?: boolean;
  isAlert?: boolean;
}

function TimelineRow({ item, isLast }: { item: TimelineItem; isLast: boolean }) {
  return (
    <div className="flex gap-4 relative">
      {/* Connector line */}
      {!isLast && (
        <div
          className="absolute left-[18px] top-10 bottom-0 w-px"
          style={{ background: 'var(--tempo-border-md)' }}
        />
      )}

      {/* Dot */}
      <div className="relative flex-shrink-0 mt-1">
        <div
          className="w-9 h-9 rounded-full flex items-center justify-center"
          style={{
            background: item.isAlert ? 'var(--tempo-red-bg)' : `${item.accentColor}18`,
            border: `1.5px solid ${item.isAlert ? 'var(--tempo-red)' : item.accentColor}`,
            opacity: item.isCompleted ? 0.4 : 1,
          }}
        >
          {item.icon}
        </div>
      </div>

      {/* Card */}
      <div
        className="flex-1 rounded-2xl p-4 mb-4"
        style={{
          background: 'var(--tempo-card)',
          border: `1px solid ${item.isAlert ? 'rgba(248,113,113,0.2)' : 'var(--tempo-border)'}`,
          opacity: item.isCompleted ? 0.45 : 1,
        }}
      >
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0 mr-3">
            <p className="text-sm font-semibold" style={{ color: item.isAlert ? 'var(--tempo-red)' : 'var(--tempo-text)' }}>
              {item.title}
            </p>
            <p className="text-xs mt-0.5 leading-relaxed" style={{ color: 'var(--tempo-text-dim)' }}>
              {item.description}
            </p>
          </div>
          <span
            className="text-base font-bold flex-shrink-0"
            style={{ color: item.accentColor, fontVariantNumeric: 'tabular-nums' }}
          >
            {item.time}
          </span>
        </div>
      </div>
    </div>
  );
}

export function MorningTimeline() {
  const navigate = useNavigate();
  const { routineData, eventData, parsedActivities, homeAddress, commuteData, setCommuteData, notificationPreferences, setNotificationPreferences } = useRoutine();
  const [showNotificationSettings, setShowNotificationSettings] = useState(false);
  const [routineAdjustment, setRoutineAdjustment] = useState<string | null>(null);
  const [currentTime, setCurrentTime] = useState(new Date());
  const [commuteLoading, setCommuteLoading] = useState(false);
  const [commuteError, setCommuteError] = useState<string | null>(null);
  const trafficAlertFired = useRef(false);

  useEffect(() => {
    const adjustment = localStorage.getItem('routineAdjustment');
    if (adjustment) setRoutineAdjustment(adjustment);
    const timer = setInterval(() => setCurrentTime(new Date()), 60000);
    return () => clearInterval(timer);
  }, []);

  // Fetch real commute data when home address is available
  useEffect(() => {
    if (!homeAddress.trim()) return;
    setCommuteLoading(true);
    getCommuteToLMU(homeAddress)
      .then((result) => {
        setCommuteData(result);
        // Clear stale adjustment if traffic is now gone
        if (result.trafficDelayMinutes < 3 && routineAdjustment) {
          localStorage.removeItem('routineAdjustment');
          setRoutineAdjustment(null);
        }
        // Auto-trigger traffic adjustment if any real delay detected (3+ min)
        if (result.trafficDelayMinutes >= 3 && !routineAdjustment) {
          localStorage.setItem('routineAdjustment', 'quick-breakfast');
          setRoutineAdjustment('quick-breakfast');
          // Fire traffic alert notification once
          if (!trafficAlertFired.current) {
            trafficAlertFired.current = true;
            const [eh, em] = eventData.startTime.split(':').map(Number);
            const leaveMin = eh * 60 + em - parseInt(eventData.arrivalPreference) - result.durationMinutes;
            scheduleTrafficAlert(result.trafficDelayMinutes, leaveMin, eventData.eventTitle);
          }
        }
      })
      .catch((err) => {
        setCommuteError(err instanceof Error ? err.message : String(err));
      })
      .finally(() => setCommuteLoading(false));
  }, [homeAddress]);

  const formatTime = (minutes: number) => {
    let mins = minutes;
    while (mins < 0) mins += 24 * 60;
    while (mins >= 24 * 60) mins -= 24 * 60;
    const hours = Math.floor(mins / 60);
    const min = mins % 60;
    const period = hours >= 12 ? 'PM' : 'AM';
    const displayHours = hours > 12 ? hours - 12 : hours === 0 ? 12 : hours;
    return `${displayHours}:${min.toString().padStart(2, '0')} ${period}`;
  };

  const isTimePassed = (timeInMinutes: number) => {
    const now = currentTime.getHours() * 60 + currentTime.getMinutes();
    return now > timeInMinutes;
  };

  const buildTimeline = (): TimelineItem[] => {
    const timeline: TimelineItem[] = [];

    const [eventHours, eventMinutes] = eventData.startTime.split(':').map(Number);
    const eventTime = eventHours * 60 + eventMinutes;
    const arrivalBuffer = parseInt(eventData.arrivalPreference);
    const commute = commuteData ? commuteData.durationMinutes : 60; // real or fallback
    const readyDuration = parseInt(routineData.readyHours) * 60 + parseInt(routineData.readyMinutes);
    const breakfastDuration = routineData.hasBreakfast ? parseInt(routineData.breakfastDuration) : 0;

    const extraTime = parsedActivities.length > 0
      ? parsedActivities.reduce((sum, a) => sum + a.duration, 0)
      : 0;

    // Work backwards from class time
    const arriveTime = eventTime - arrivalBuffer;
    const leaveTime  = arriveTime - commute;

    // Determine order: does breakfast come before or after getting ready?
    const routineText = routineData.morningRoutine.toLowerCase();
    const breakfastBeforeReady =
      routineText.indexOf('breakfast') !== -1 &&
      ['shower', 'get ready', 'dressed', 'dress'].some(kw => routineText.indexOf(kw) !== -1) &&
      routineText.indexOf('breakfast') < Math.min(
        ...['shower', 'get ready', 'dressed', 'dress']
          .map(kw => routineText.indexOf(kw))
          .filter(i => i !== -1)
      );

    // Calculate start times working backwards from leaveTime
    let readyStart: number, breakfastStart: number, wakeUpTime: number;

    if (!routineData.hasBreakfast) {
      // No breakfast: wake up → [extra activities] → get ready → leave
      readyStart   = leaveTime - readyDuration;
      wakeUpTime   = readyStart - extraTime;
      breakfastStart = -1;
    } else if (breakfastBeforeReady) {
      // Breakfast first: wake up → [extra] → breakfast → get ready → leave
      readyStart     = leaveTime - readyDuration;
      breakfastStart = readyStart - breakfastDuration;
      wakeUpTime     = breakfastStart - extraTime;
    } else {
      // Get ready first: wake up → [extra] → get ready → breakfast → leave
      breakfastStart = leaveTime - breakfastDuration;
      readyStart     = breakfastStart - readyDuration;
      wakeUpTime     = readyStart - extraTime;
    }

    const ACCENT = 'var(--tempo-accent)';
    const BLUE   = 'var(--tempo-blue)';
    const AMBER  = 'var(--tempo-amber)';
    const GREEN  = 'var(--tempo-green)';
    const RED    = 'var(--tempo-red)';

    // Use real traffic delay from Mapbox (minimum 5 min to be meaningful)
    const trafficDelay = commuteData ? Math.max(5, commuteData.trafficDelayMinutes) : 10;

    // Traffic adjustment variants
    if (routineAdjustment === 'quick-breakfast') {
      const adjLeave = leaveTime - trafficDelay;
      const adjBreakfastDur = Math.min(breakfastDuration, 15);
      const adjBreakfastStart = adjLeave - adjBreakfastDur;
      const adjReadyStart = adjBreakfastStart - readyDuration;
      const adjWake = adjReadyStart - extraTime;
      timeline.push({ icon: <AlertTriangle className="w-4 h-4" style={{ color: RED }} />, title: 'Traffic Detected', time: formatTime(adjWake - 5), description: `+${trafficDelay} min delay — schedule adjusted`, accentColor: RED, isAlert: true, isCompleted: isTimePassed(adjWake - 5) });
      timeline.push({ icon: <Sun className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Wake Up (Earlier)', time: formatTime(adjWake), description: 'Earlier start due to traffic', accentColor: ACCENT, isCompleted: isTimePassed(adjWake) });
      timeline.push({ icon: <Clock className="w-4 h-4" style={{ color: BLUE }} />, title: 'Get Ready', time: formatTime(adjReadyStart), description: `${routineData.readyHours}h ${routineData.readyMinutes}m`, accentColor: BLUE, isCompleted: isTimePassed(adjReadyStart) });
      timeline.push({ icon: <Coffee className="w-4 h-4" style={{ color: AMBER }} />, title: 'Quick Breakfast', time: formatTime(adjBreakfastStart), description: `${adjBreakfastDur} min — shortened`, accentColor: AMBER, isCompleted: isTimePassed(adjBreakfastStart) });
      timeline.push({ icon: <Home className="w-4 h-4" style={{ color: GREEN }} />, title: 'Leave Home', time: formatTime(adjLeave), description: `Leave ${trafficDelay} min early`, accentColor: GREEN, isCompleted: isTimePassed(adjLeave) });
      timeline.push({ icon: <MapPin className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Arrive', time: formatTime(arriveTime), description: `${eventData.eventTitle}`, accentColor: ACCENT, isCompleted: isTimePassed(arriveTime) });
      return timeline;
    }

    if (routineAdjustment === 'skip-breakfast') {
      const adjLeave = leaveTime - trafficDelay;
      const adjReadyStart = adjLeave - readyDuration;
      const adjWake = adjReadyStart - extraTime;
      timeline.push({ icon: <AlertTriangle className="w-4 h-4" style={{ color: RED }} />, title: 'Traffic Detected', time: formatTime(adjWake - 5), description: `+${trafficDelay} min delay — breakfast skipped`, accentColor: RED, isAlert: true, isCompleted: isTimePassed(adjWake - 5) });
      timeline.push({ icon: <Sun className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Wake Up (Earlier)', time: formatTime(adjWake), description: 'No breakfast today', accentColor: ACCENT, isCompleted: isTimePassed(adjWake) });
      timeline.push({ icon: <Clock className="w-4 h-4" style={{ color: BLUE }} />, title: 'Get Ready', time: formatTime(adjReadyStart), description: `${routineData.readyHours}h ${routineData.readyMinutes}m`, accentColor: BLUE, isCompleted: isTimePassed(adjReadyStart) });
      timeline.push({ icon: <Home className="w-4 h-4" style={{ color: GREEN }} />, title: 'Leave Home', time: formatTime(adjLeave), description: `Leave ${trafficDelay} min early`, accentColor: GREEN, isCompleted: isTimePassed(adjLeave) });
      timeline.push({ icon: <MapPin className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Arrive', time: formatTime(arriveTime), description: `${eventData.eventTitle}`, accentColor: ACCENT, isCompleted: isTimePassed(arriveTime) });
      return timeline;
    }

    if (routineAdjustment === 'coffee-shop') {
      const adjLeave = leaveTime - trafficDelay;
      const adjReadyStart = adjLeave - readyDuration;
      const adjWake = adjReadyStart - extraTime;
      timeline.push({ icon: <AlertTriangle className="w-4 h-4" style={{ color: RED }} />, title: 'Traffic Detected', time: formatTime(adjWake - 5), description: `+${trafficDelay} min — grab coffee on the way`, accentColor: RED, isAlert: true, isCompleted: isTimePassed(adjWake - 5) });
      timeline.push({ icon: <Sun className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Wake Up (Earlier)', time: formatTime(adjWake), description: 'Skip breakfast at home', accentColor: ACCENT, isCompleted: isTimePassed(adjWake) });
      timeline.push({ icon: <Clock className="w-4 h-4" style={{ color: BLUE }} />, title: 'Get Ready', time: formatTime(adjReadyStart), description: `${routineData.readyHours}h ${routineData.readyMinutes}m`, accentColor: BLUE, isCompleted: isTimePassed(adjReadyStart) });
      timeline.push({ icon: <Home className="w-4 h-4" style={{ color: GREEN }} />, title: 'Leave Home', time: formatTime(adjLeave), description: `Leave ${trafficDelay} min early`, accentColor: GREEN, isCompleted: isTimePassed(adjLeave) });
      timeline.push({ icon: <Coffee className="w-4 h-4" style={{ color: AMBER }} />, title: 'Coffee Stop', time: formatTime(adjLeave + 10), description: 'Grab something on the way', accentColor: AMBER, isCompleted: isTimePassed(adjLeave + 10) });
      timeline.push({ icon: <MapPin className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Arrive', time: formatTime(arriveTime), description: `${eventData.eventTitle}`, accentColor: ACCENT, isCompleted: isTimePassed(arriveTime) });
      return timeline;
    }

    // Default timeline
    timeline.push({ icon: <Sun className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Wake Up', time: formatTime(wakeUpTime), description: 'Good morning!', accentColor: ACCENT, isCompleted: isTimePassed(wakeUpTime) });

    if (!routineData.hasBreakfast) {
      timeline.push({ icon: <Clock className="w-4 h-4" style={{ color: BLUE }} />, title: 'Get Ready', time: formatTime(readyStart), description: `${routineData.readyHours}h ${routineData.readyMinutes}m`, accentColor: BLUE, isCompleted: isTimePassed(readyStart) });
    } else if (breakfastBeforeReady) {
      timeline.push({ icon: <Coffee className="w-4 h-4" style={{ color: AMBER }} />, title: 'Breakfast', time: formatTime(breakfastStart), description: `${routineData.breakfastDuration} min`, accentColor: AMBER, isCompleted: isTimePassed(breakfastStart) });
      timeline.push({ icon: <Clock className="w-4 h-4" style={{ color: BLUE }} />, title: 'Get Ready', time: formatTime(readyStart), description: `${routineData.readyHours}h ${routineData.readyMinutes}m`, accentColor: BLUE, isCompleted: isTimePassed(readyStart) });
    } else {
      timeline.push({ icon: <Clock className="w-4 h-4" style={{ color: BLUE }} />, title: 'Get Ready', time: formatTime(readyStart), description: `${routineData.readyHours}h ${routineData.readyMinutes}m`, accentColor: BLUE, isCompleted: isTimePassed(readyStart) });
      timeline.push({ icon: <Coffee className="w-4 h-4" style={{ color: AMBER }} />, title: 'Breakfast', time: formatTime(breakfastStart), description: `${routineData.breakfastDuration} min`, accentColor: AMBER, isCompleted: isTimePassed(breakfastStart) });
    }

    timeline.push({ icon: <Home className="w-4 h-4" style={{ color: GREEN }} />, title: 'Leave Home', time: formatTime(leaveTime), description: `${commute} min commute to campus`, accentColor: GREEN, isCompleted: isTimePassed(leaveTime) });
    timeline.push({ icon: <MapPin className="w-4 h-4" style={{ color: ACCENT }} />, title: 'Arrive', time: formatTime(arriveTime), description: `${eventData.eventTitle}${arrivalBuffer > 0 ? ` · ${arrivalBuffer} min early` : ''}`, accentColor: ACCENT, isCompleted: isTimePassed(arriveTime) });

    return timeline;
  };

  const timelineData = buildTimeline();

  if (showNotificationSettings) {
    const notifTypes = [
      { key: 'wakeUp', label: 'Wake-Up', icon: <Sun className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} /> },
      ...(routineData.hasBreakfast ? [{ key: 'breakfast', label: 'Breakfast', icon: <Coffee className="w-4 h-4" style={{ color: 'var(--tempo-amber)' }} /> }] : []),
      { key: 'preparationStart', label: 'Start Getting Ready', icon: <Clock className="w-4 h-4" style={{ color: 'var(--tempo-blue)' }} /> },
      { key: 'leaveHome', label: 'Leave Home', icon: <Home className="w-4 h-4" style={{ color: 'var(--tempo-green)' }} /> },
      { key: 'trafficWarning', label: 'Traffic Warning', icon: <AlertTriangle className="w-4 h-4" style={{ color: 'var(--tempo-red)' }} /> },
    ] as { key: keyof typeof notificationPreferences; label: string; icon: React.ReactNode }[];

    return (
      <div className="min-h-screen flex flex-col" style={{ background: 'var(--tempo-bg)' }}>
        <div className="px-6 pt-12 pb-6" style={{ borderBottom: '1px solid var(--tempo-border)' }}>
          <button onClick={() => setShowNotificationSettings(false)} className="flex items-center gap-2 mb-5" style={{ color: 'var(--tempo-text-muted)' }}>
            <ArrowLeft className="w-4 h-4" /><span className="text-sm">Back</span>
          </button>
          <h1 className="text-2xl font-bold" style={{ color: 'var(--tempo-text)' }}>Notifications</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--tempo-text-muted)' }}>Choose how you want to be reminded</p>
        </div>

        <div className="flex-1 px-6 py-6 space-y-3 overflow-y-auto">
          {notifTypes.map(({ key, label, icon }) => (
            <div key={key} className="rounded-2xl p-5" style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border)' }}>
              <div className="flex items-center gap-3 mb-3">
                <div className="w-9 h-9 rounded-full flex items-center justify-center" style={{ background: 'var(--tempo-accent-bg)' }}>{icon}</div>
                <span className="text-sm font-medium" style={{ color: 'var(--tempo-text)' }}>{label}</span>
              </div>
              <select
                value={notificationPreferences[key] as string}
                onChange={(e) => setNotificationPreferences({ ...notificationPreferences, [key]: e.target.value })}
                className="w-full px-4 py-3 rounded-xl text-sm focus:outline-none"
                style={{ background: 'var(--tempo-card-alt)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text)', colorScheme: 'light' }}
              >
                <option value="alarm">Alarm</option>
                <option value="push">Push Notification</option>
                <option value="email">Email</option>
                <option value="none">None</option>
              </select>
            </div>
          ))}
        </div>

        <div className="px-6 pb-8 pt-4" style={{ borderTop: '1px solid var(--tempo-border)' }}>
          <button
            onClick={() => {
              // Schedule notifications based on current timeline + saved preferences
              const [eh, em] = eventData.startTime.split(':').map(Number);
              const eventTime = eh * 60 + em;
              const arrBuf = parseInt(eventData.arrivalPreference);
              const commute = commuteData ? commuteData.durationMinutes : 60;
              const readyDur = parseInt(routineData.readyHours) * 60 + parseInt(routineData.readyMinutes);
              const bfDur = routineData.hasBreakfast ? parseInt(routineData.breakfastDuration) : 0;
              const extraDur = parsedActivities.reduce((s, a) => s + a.duration, 0);
              const leaveTime = eventTime - arrBuf - commute;
              const bfStart = routineData.hasBreakfast ? leaveTime - bfDur : null;
              const readyStart = bfStart !== null ? bfStart - readyDur : leaveTime - readyDur;
              const wakeUp = readyStart - extraDur;
              scheduleRoutineNotifications({
                wakeUpMinutes: wakeUp,
                readyMinutes: readyStart,
                breakfastMinutes: bfStart,
                leaveMinutes: leaveTime,
                preferences: {
                  wakeUp: notificationPreferences.wakeUp,
                  preparationStart: notificationPreferences.preparationStart,
                  breakfast: notificationPreferences.breakfast,
                  leaveHome: notificationPreferences.leaveHome,
                },
                eventTitle: eventData.eventTitle,
                trafficDelay: commuteData && commuteData.trafficDelayMinutes >= 3 ? commuteData.trafficDelayMinutes : undefined,
              });
              setShowNotificationSettings(false);
            }}
            className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95"
            style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
          >
            Save & Schedule Alerts
          </button>
        </div>
      </div>
    );
  }

  // Wake up time for the hero card — must match buildTimeline logic
  const [eventHoursHero, eventMinutesHero] = eventData.startTime.split(':').map(Number);
  const eventTimeHero = eventHoursHero * 60 + eventMinutesHero;
  const readyDurationHero = parseInt(routineData.readyHours) * 60 + parseInt(routineData.readyMinutes);
  const breakfastDurationHero = routineData.hasBreakfast ? parseInt(routineData.breakfastDuration) : 0;
  const extraTimeHero = parsedActivities.reduce((sum, a) => sum + a.duration, 0);
  const commuteHero = commuteData ? commuteData.durationMinutes : 60;
  const leaveTimeHero = eventTimeHero - parseInt(eventData.arrivalPreference) - commuteHero;
  const wakeUpTimeHero = leaveTimeHero - readyDurationHero - breakfastDurationHero - extraTimeHero;

  return (
    <div className="min-h-screen flex flex-col" style={{ background: 'var(--tempo-bg)' }}>
      {/* Header */}
      <div className="px-6 pt-12 pb-6" style={{ borderBottom: '1px solid var(--tempo-border)' }}>
        <div className="flex items-center justify-between mb-5">
          <button onClick={() => navigate('/schedule')} className="flex items-center gap-2" style={{ color: 'var(--tempo-text-muted)' }}>
            <ArrowLeft className="w-4 h-4" /><span className="text-sm">Back</span>
          </button>
          <UserMenu />
        </div>
        <h1 className="text-2xl font-bold" style={{ color: 'var(--tempo-text)' }}>Your Morning</h1>
        <p className="text-sm mt-1" style={{ color: 'var(--tempo-text-muted)' }}>{eventData.eventTitle} · {eventData.startTime}</p>
      </div>

      {/* Live traffic banner */}
      {commuteLoading && (
        <div className="px-6 pt-4">
          <div className="rounded-xl px-4 py-3 flex items-center gap-2" style={{ background: 'var(--tempo-accent-bg)' }}>
            <Navigation className="w-3.5 h-3.5 animate-pulse" style={{ color: 'var(--tempo-accent)' }} />
            <span className="text-xs" style={{ color: 'var(--tempo-accent)' }}>Checking live traffic to LMU...</span>
          </div>
        </div>
      )}
      {commuteError && !commuteLoading && (
        <div className="px-6 pt-4">
          <div className="rounded-xl px-4 py-3" style={{ background: 'var(--tempo-red-bg)' }}>
            <span className="text-xs font-mono" style={{ color: 'var(--tempo-red)' }}>Traffic error: {commuteError}</span>
          </div>
        </div>
      )}
      {commuteData && !commuteLoading && (
        <div className="px-6 pt-4">
          <div
            className="rounded-xl px-4 py-3 flex items-center gap-2"
            style={{
              background: commuteData.trafficLevel === 'none' || commuteData.trafficLevel === 'light'
                ? 'var(--tempo-green-bg)'
                : commuteData.trafficLevel === 'moderate'
                ? '#fff7ed'
                : 'var(--tempo-red-bg)',
            }}
          >
            <Navigation
              className="w-3.5 h-3.5 flex-shrink-0"
              style={{
                color: commuteData.trafficLevel === 'none' || commuteData.trafficLevel === 'light'
                  ? 'var(--tempo-green)'
                  : commuteData.trafficLevel === 'moderate'
                  ? 'var(--tempo-amber)'
                  : 'var(--tempo-red)',
              }}
            />
            <span className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
              {commuteData.summary}
              <span className="block opacity-60 mt-0.5">From: {commuteData.resolvedAddress}</span>
            </span>
          </div>
        </div>
      )}

      {/* Hero wake-up card */}
      <div className="px-6 pt-5 pb-2">
        <div
          className="rounded-2xl p-5 flex items-center justify-between"
          style={{ background: 'var(--tempo-accent-bg)', border: '1px solid rgba(2,132,199,0.2)' }}
        >
          <div>
            <p className="text-xs font-medium mb-1" style={{ color: 'var(--tempo-accent)' }}>WAKE UP</p>
            <p className="text-3xl font-bold tracking-tight" style={{ color: 'var(--tempo-text)' }}>
              {(() => { let m = wakeUpTimeHero; while(m<0) m+=1440; while(m>=1440) m-=1440; const h=Math.floor(m/60); const min=m%60; const p=h>=12?'PM':'AM'; const dh=h>12?h-12:h===0?12:h; return `${dh}:${min.toString().padStart(2,'0')} ${p}`; })()}
            </p>
          </div>
          <div
            className="w-14 h-14 rounded-full flex items-center justify-center"
            style={{ background: 'var(--tempo-accent)', boxShadow: '0 0 20px rgba(2,132,199,0.3)' }}
          >
            <Sun className="w-7 h-7 text-white" />
          </div>
        </div>
      </div>

      {/* Timeline */}
      <div className="flex-1 px-6 py-5 overflow-y-auto">
        {timelineData.map((item, i) => (
          <TimelineRow key={i} item={item} isLast={i === timelineData.length - 1} />
        ))}
      </div>

      {/* Actions */}
      <div className="px-6 pb-8 pt-4 space-y-3" style={{ borderTop: '1px solid var(--tempo-border)' }}>
        <button
          onClick={() => navigate('/notification')}
          className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95 flex items-center justify-center gap-2"
          style={{
            background: commuteData && commuteData.trafficLevel !== 'none' ? 'var(--tempo-red)' : 'var(--tempo-accent)',
            color: '#ffffff',
          }}
        >
          <Navigation className="w-4 h-4" />
          {commuteData
            ? commuteData.trafficLevel === 'none' || commuteData.trafficLevel === 'light'
              ? `Traffic looks clear · ${commuteData.durationMinutes} min`
              : `Traffic alert · +${commuteData.trafficDelayMinutes} min delay`
            : 'View Traffic Conditions'}
        </button>
        <div className="flex gap-3">
          <button
            onClick={() => navigate('/setup')}
            className="flex-1 py-3.5 rounded-2xl text-sm font-medium transition-all active:scale-95"
            style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text-muted)' }}
          >
            Edit Preferences
          </button>
          <button
            onClick={() => setShowNotificationSettings(true)}
            className="flex-1 py-3.5 rounded-2xl text-sm font-medium transition-all active:scale-95 flex items-center justify-center gap-2"
            style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border-md)', color: 'var(--tempo-text-muted)' }}
          >
            <Settings className="w-4 h-4" /> Alerts
          </button>
        </div>
      </div>
    </div>
  );
}
