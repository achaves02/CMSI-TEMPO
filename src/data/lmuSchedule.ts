export type Weekday = 'Mon' | 'Tue' | 'Wed' | 'Thu' | 'Fri';

export interface CourseEvent {
  id: string;
  courseCode: string;
  courseName: string;
  instructor: string;
  building: string;
  room: string;
  startTime: string; // "HH:MM" 24-hour
  endTime: string;
  days: Weekday[];
  color: string;
}

/** Sample LMU spring semester schedule */
export const lmuSchedule: CourseEvent[] = [
  {
    id: '1',
    courseCode: 'CMSI 5998',
    courseName: 'Ubiquitous Computing',
    instructor: 'Prof. Mantha',
    building: 'Doolan Hall',
    room: 'DH 101',
    startTime: '11:00',
    endTime: '12:15',
    days: ['Tue', 'Thu'],
    color: '#0284c7',
  },
  {
    id: '2',
    courseCode: 'CMSI 5260',
    courseName: 'Human-Computer Interaction',
    instructor: 'Prof. Rossi',
    building: 'Foley Annex',
    room: 'FA 204',
    startTime: '14:00',
    endTime: '15:15',
    days: ['Tue', 'Thu'],
    color: '#7c3aed',
  },
  {
    id: '3',
    courseCode: 'CMSI 5100',
    courseName: 'Advanced Algorithms',
    instructor: 'Prof. Garcia',
    building: 'Pereira Hall',
    room: 'PH 301',
    startTime: '09:30',
    endTime: '10:20',
    days: ['Mon', 'Wed', 'Fri'],
    color: '#059669',
  },
  {
    id: '4',
    courseCode: 'CMSI 5400',
    courseName: 'Machine Learning',
    instructor: 'Prof. Chen',
    building: 'Doolan Hall',
    room: 'DH 215',
    startTime: '13:00',
    endTime: '13:50',
    days: ['Mon', 'Wed', 'Fri'],
    color: '#d97706',
  },
];

const WEEKDAY_NAMES: Weekday[] = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];

function toWeekday(jsDay: number): Weekday | null {
  if (jsDay === 0 || jsDay === 6) return null;
  return WEEKDAY_NAMES[jsDay - 1];
}

/** Returns the Weekday label for today, or null on weekends. */
export function getTodayWeekday(): Weekday | null {
  return toWeekday(new Date().getDay());
}

/** Returns all courses scheduled for a given weekday, sorted by start time. */
export function getCoursesForDay(day: Weekday): CourseEvent[] {
  return lmuSchedule
    .filter(c => c.days.includes(day))
    .sort((a, b) => a.startTime.localeCompare(b.startTime));
}

/** Returns all courses scheduled for today, sorted by start time. */
export function getTodayCourses(): CourseEvent[] {
  const today = getTodayWeekday();
  if (!today) return [];
  return getCoursesForDay(today);
}

/**
 * Returns courses for the next school day that has classes.
 * On weekends or after all today's classes are done, looks ahead to the next weekday.
 */
export function getNextSchoolDayCourses(): { day: string; courses: CourseEvent[] } {
  const now = new Date();
  const nowMinutes = now.getHours() * 60 + now.getMinutes();
  const jsDay = now.getDay();

  // Check remaining classes today first (weekdays only)
  const todayWeekday = toWeekday(jsDay);
  if (todayWeekday) {
    const todayCourses = getCoursesForDay(todayWeekday);
    const remaining = todayCourses.filter(c => {
      const [h, m] = c.startTime.split(':').map(Number);
      return h * 60 + m > nowMinutes;
    });
    if (remaining.length > 0) return { day: 'Today', courses: remaining };
  }

  // Look ahead up to 7 days for the next day with classes
  for (let offset = 1; offset <= 7; offset++) {
    const nextDate = new Date(now);
    nextDate.setDate(now.getDate() + offset);
    const nextJsDay = nextDate.getDay();
    const nextWeekday = toWeekday(nextJsDay);
    if (!nextWeekday) continue;

    const courses = getCoursesForDay(nextWeekday);
    if (courses.length > 0) {
      const label = offset === 1 ? 'Tomorrow' : nextDate.toLocaleDateString('en-US', { weekday: 'long' });
      return { day: label, courses };
    }
  }

  return { day: 'Upcoming', courses: [] };
}

/** Returns the next upcoming course today (by current time), or the first one if all are past. */
export function getNextCourse(courses: CourseEvent[]): CourseEvent | null {
  if (courses.length === 0) return null;
  const now = new Date();
  const nowMinutes = now.getHours() * 60 + now.getMinutes();
  const upcoming = courses.find(c => {
    const [h, m] = c.startTime.split(':').map(Number);
    return h * 60 + m > nowMinutes;
  });
  return upcoming ?? courses[0];
}

/** Formats a 24h "HH:MM" string to "h:MM AM/PM". */
export function formatCourseTime(time: string): string {
  const [h, m] = time.split(':').map(Number);
  const period = h >= 12 ? 'PM' : 'AM';
  const displayH = h > 12 ? h - 12 : h === 0 ? 12 : h;
  return `${displayH}:${String(m).padStart(2, '0')} ${period}`;
}
