import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import type { ParsedActivity } from '../services/aiRoutineParser';
import type { CourseEvent } from '../../data/lmuSchedule';
import type { CommuteResult } from '../services/trafficService';

interface RoutineData {
  hasBreakfast: boolean;
  breakfastDuration: string;
  readyHours: string;
  readyMinutes: string;
  morningRoutine: string;
}

interface EventData {
  eventTitle: string;
  location: string;
  startTime: string;
  arrivalPreference: string;
}

interface NotificationPreferences {
  wakeUp: 'push' | 'alarm' | 'email' | 'none';
  breakfast: 'push' | 'alarm' | 'email' | 'none';
  preparationStart: 'push' | 'alarm' | 'email' | 'none';
  leaveHome: 'push' | 'alarm' | 'email' | 'none';
  trafficWarning: 'push' | 'alarm' | 'email' | 'none';
  wakeUpSound?: string;
  breakfastSound?: string;
  preparationStartSound?: string;
  leaveHomeSound?: string;
  trafficWarningSound?: string;
}

interface UserProfile {
  email: string;
  name?: string;
  appleUserId?: string; // set when signed in with Apple
}

interface RoutineContextType {
  routineData: RoutineData;
  setRoutineData: (data: RoutineData) => void;
  parsedActivities: ParsedActivity[];
  setParsedActivities: (activities: ParsedActivity[]) => void;
  selectedCourse: CourseEvent | null;
  setSelectedCourse: (course: CourseEvent | null) => void;
  arrivalBuffer: string;
  setArrivalBuffer: (buffer: string) => void;
  eventData: EventData;
  setEventData: (data: EventData) => void;
  notificationPreferences: NotificationPreferences;
  setNotificationPreferences: (prefs: NotificationPreferences) => void;
  homeAddress: string;
  setHomeAddress: (address: string) => void;
  commuteData: CommuteResult | null;
  setCommuteData: (data: CommuteResult | null) => void;
  userEmail: string;
  setUserEmail: (email: string) => void;
  userProfile: UserProfile | null;
  setUserProfile: (profile: UserProfile | null) => void;
  resetAll: () => void;
}

const defaultRoutineData: RoutineData = {
  hasBreakfast: true,
  breakfastDuration: '30',
  readyHours: '1',
  readyMinutes: '0',
  morningRoutine: '',
};

const defaultEventData: EventData = {
  eventTitle: 'CMSI 5998 – Ubiquitous Computing',
  location: 'Doolan Hall 101',
  startTime: '11:00',
  arrivalPreference: '10',
};

const defaultNotificationPreferences: NotificationPreferences = {
  wakeUp: 'alarm',
  breakfast: 'push',
  preparationStart: 'push',
  leaveHome: 'alarm',
  trafficWarning: 'push',
};

function load<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function save(key: string, value: unknown) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch {}
}

const RoutineContext = createContext<RoutineContextType | undefined>(undefined);

export function RoutineProvider({ children }: { children: ReactNode }) {
  const [routineData, setRoutineDataRaw] = useState<RoutineData>(() => load('tempo_routineData', defaultRoutineData));
  const [parsedActivities, setParsedActivitiesRaw] = useState<ParsedActivity[]>(() => load('tempo_parsedActivities', []));
  const [selectedCourse, setSelectedCourseRaw] = useState<CourseEvent | null>(() => load('tempo_selectedCourse', null));
  const [arrivalBuffer, setArrivalBufferRaw] = useState<string>(() => load('tempo_arrivalBuffer', '10'));
  const [eventData, setEventDataRaw] = useState<EventData>(() => load('tempo_eventData', defaultEventData));
  const [notificationPreferences, setNotificationPreferencesRaw] = useState<NotificationPreferences>(() => load('tempo_notifPrefs', defaultNotificationPreferences));
  const [homeAddress, setHomeAddressRaw] = useState<string>(() => load('tempo_homeAddress', ''));
  const [commuteData, setCommuteData] = useState<CommuteResult | null>(null);
  const [userEmail, setUserEmailRaw] = useState<string>(() => load('tempo_userEmail', ''));
  const [userProfile, setUserProfileRaw] = useState<UserProfile | null>(() => load('tempo_userProfile', null));

  // Persist every piece of state automatically
  const setRoutineData = (v: RoutineData) => { setRoutineDataRaw(v); save('tempo_routineData', v); };
  const setParsedActivities = (v: ParsedActivity[]) => { setParsedActivitiesRaw(v); save('tempo_parsedActivities', v); };
  const setSelectedCourse = (v: CourseEvent | null) => { setSelectedCourseRaw(v); save('tempo_selectedCourse', v); };
  const setArrivalBuffer = (v: string) => { setArrivalBufferRaw(v); save('tempo_arrivalBuffer', v); };
  const setEventData = (v: EventData) => { setEventDataRaw(v); save('tempo_eventData', v); };
  const setNotificationPreferences = (v: NotificationPreferences) => { setNotificationPreferencesRaw(v); save('tempo_notifPrefs', v); };
  const setHomeAddress = (v: string) => { setHomeAddressRaw(v); save('tempo_homeAddress', v); };
  const setUserEmail = (v: string) => { setUserEmailRaw(v); save('tempo_userEmail', v); };
  const setUserProfile = (v: UserProfile | null) => { setUserProfileRaw(v); save('tempo_userProfile', v); };

  const resetAll = () => {
    setRoutineData(defaultRoutineData);
    setParsedActivities([]);
    setSelectedCourse(null);
    setArrivalBuffer('10');
    setEventData(defaultEventData);
    setNotificationPreferences(defaultNotificationPreferences);
    setHomeAddress('');
    // Keep userEmail and userProfile so the user stays signed in
    localStorage.removeItem('routineAdjustment');
  };

  return (
    <RoutineContext.Provider value={{
      routineData, setRoutineData,
      parsedActivities, setParsedActivities,
      selectedCourse, setSelectedCourse,
      arrivalBuffer, setArrivalBuffer,
      eventData, setEventData,
      notificationPreferences, setNotificationPreferences,
      homeAddress, setHomeAddress,
      commuteData, setCommuteData,
      userEmail, setUserEmail,
      userProfile, setUserProfile,
      resetAll,
    }}>
      {children}
    </RoutineContext.Provider>
  );
}

export function useRoutine() {
  const context = useContext(RoutineContext);
  if (context === undefined) {
    throw new Error('useRoutine must be used within a RoutineProvider');
  }
  return context;
}
