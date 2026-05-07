import { LocalNotifications } from '@capacitor/local-notifications';

export type NotifPref = 'push' | 'alarm' | 'email' | 'none';

export interface SchedulePayload {
  wakeUpMinutes: number;       // minutes from midnight
  readyMinutes: number;
  breakfastMinutes: number | null;
  leaveMinutes: number;
  preferences: {
    wakeUp: NotifPref;
    preparationStart: NotifPref;
    breakfast: NotifPref;
    leaveHome: NotifPref;
  };
  eventTitle: string;
  trafficDelay?: number;       // set when traffic detected
}

const NOTIF_IDS = {
  wakeUp: 1,
  ready: 2,
  breakfast: 3,
  leave: 4,
  traffic: 5,
};

/** Convert minutes-from-midnight to a Date on today (or tomorrow if already past) */
function minutesToDate(minutesFromMidnight: number): Date {
  const now = new Date();
  const target = new Date();
  target.setHours(Math.floor(minutesFromMidnight / 60), minutesFromMidnight % 60, 0, 0);
  // If already past, schedule for tomorrow
  if (target <= now) {
    target.setDate(target.getDate() + 1);
  }
  return target;
}

export async function requestNotificationPermission(): Promise<boolean> {
  const { display } = await LocalNotifications.requestPermissions();
  return display === 'granted';
}

export async function scheduleRoutineNotifications(payload: SchedulePayload): Promise<void> {
  const granted = await requestNotificationPermission();
  if (!granted) return;

  // Cancel any previously scheduled routine notifications
  await cancelRoutineNotifications();

  const notifications: Parameters<typeof LocalNotifications.schedule>[0]['notifications'] = [];

  const shouldNotify = (pref: NotifPref) => pref === 'push' || pref === 'alarm';

  if (shouldNotify(payload.preferences.wakeUp)) {
    notifications.push({
      id: NOTIF_IDS.wakeUp,
      title: '⏰ Wake Up — Tempo',
      body: payload.trafficDelay
        ? `Traffic detected — earlier start today. ${payload.eventTitle} later.`
        : `Good morning! Time to start your routine for ${payload.eventTitle}.`,
      schedule: { at: minutesToDate(payload.wakeUpMinutes) },
      sound: 'default',
      smallIcon: 'ic_stat_icon_config_sample',
      actionTypeId: '',
      extra: null,
    });
  }

  if (shouldNotify(payload.preferences.preparationStart)) {
    notifications.push({
      id: NOTIF_IDS.ready,
      title: '🪥 Time to Get Ready — Tempo',
      body: `Start getting ready now to make it to ${payload.eventTitle} on time.`,
      schedule: { at: minutesToDate(payload.readyMinutes) },
      sound: 'default',
      smallIcon: 'ic_stat_icon_config_sample',
      actionTypeId: '',
      extra: null,
    });
  }

  if (payload.breakfastMinutes !== null && shouldNotify(payload.preferences.breakfast)) {
    notifications.push({
      id: NOTIF_IDS.breakfast,
      title: '☕ Breakfast Time — Tempo',
      body: payload.trafficDelay ? 'Quick breakfast — traffic today, leave earlier.' : 'Time for breakfast!',
      schedule: { at: minutesToDate(payload.breakfastMinutes) },
      sound: 'default',
      smallIcon: 'ic_stat_icon_config_sample',
      actionTypeId: '',
      extra: null,
    });
  }

  if (shouldNotify(payload.preferences.leaveHome)) {
    notifications.push({
      id: NOTIF_IDS.leave,
      title: '🚗 Time to Leave — Tempo',
      body: payload.trafficDelay
        ? `Leave now — ${payload.trafficDelay} min of traffic on your route to ${payload.eventTitle}.`
        : `Head out now to arrive on time for ${payload.eventTitle}.`,
      schedule: { at: minutesToDate(payload.leaveMinutes) },
      sound: 'default',
      smallIcon: 'ic_stat_icon_config_sample',
      actionTypeId: '',
      extra: null,
    });
  }

  if (notifications.length > 0) {
    await LocalNotifications.schedule({ notifications });
  }
}

export async function scheduleTrafficAlert(trafficDelay: number, leaveMinutes: number, eventTitle: string): Promise<void> {
  const granted = await requestNotificationPermission();
  if (!granted) return;

  // Fire traffic alert immediately
  await LocalNotifications.schedule({
    notifications: [{
      id: NOTIF_IDS.traffic,
      title: '🚨 Traffic Alert — Tempo',
      body: `${trafficDelay} min delay detected on your route. Leave ${trafficDelay} min earlier for ${eventTitle}.`,
      schedule: { at: new Date(Date.now() + 2000) }, // 2 sec delay so it feels like a push
      sound: 'default',
      smallIcon: 'ic_stat_icon_config_sample',
      actionTypeId: '',
      extra: null,
    }],
  });
}

export async function cancelRoutineNotifications(): Promise<void> {
  await LocalNotifications.cancel({
    notifications: Object.values(NOTIF_IDS).map(id => ({ id })),
  });
}
