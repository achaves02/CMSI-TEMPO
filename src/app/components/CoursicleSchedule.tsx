import { useState, useEffect } from 'react';
import { GraduationCap, MapPin, Clock, ArrowLeft, ChevronRight, Calendar, RefreshCw } from 'lucide-react';
import { useNavigate } from 'react-router';
import { useRoutine } from '../context/RoutineContext';
import {
  getNextSchoolDayCourses,
  getNextCourse,
  formatCourseTime,
  type CourseEvent,
} from '../../data/lmuSchedule';
import { UserMenu } from './UserMenu';

function Card({ children, style }: { children: React.ReactNode; style?: React.CSSProperties }) {
  return (
    <div
      className="rounded-2xl p-5"
      style={{ background: 'var(--tempo-card)', border: '1px solid var(--tempo-border)', ...style }}
    >
      {children}
    </div>
  );
}

function CourseCard({
  course,
  isSelected,
  isNext,
  onSelect,
}: {
  course: CourseEvent;
  isSelected: boolean;
  isNext: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      onClick={onSelect}
      className="w-full text-left rounded-2xl p-4 transition-all active:scale-[0.98]"
      style={{
        background: isSelected ? `${course.color}15` : 'var(--tempo-card)',
        border: `1.5px solid ${isSelected ? course.color : 'var(--tempo-border)'}`,
      }}
    >
      <div className="flex items-start gap-3">
        {/* Color dot */}
        <div
          className="w-3 h-3 rounded-full flex-shrink-0 mt-1"
          style={{ background: course.color }}
        />

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-0.5">
            <span className="text-xs font-semibold" style={{ color: course.color }}>
              {course.courseCode}
            </span>
            {isNext && (
              <span
                className="text-xs px-2 py-0.5 rounded-full font-medium"
                style={{ background: course.color, color: '#fff' }}
              >
                Next up
              </span>
            )}
          </div>
          <p className="text-sm font-semibold mb-1" style={{ color: 'var(--tempo-text)' }}>
            {course.courseName}
          </p>
          <div className="flex items-center gap-3 text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" />
              {formatCourseTime(course.startTime)} – {formatCourseTime(course.endTime)}
            </span>
            <span className="flex items-center gap-1">
              <MapPin className="w-3 h-3" />
              {course.room}
            </span>
          </div>
        </div>

        {isSelected && (
          <div
            className="w-5 h-5 rounded-full flex items-center justify-center flex-shrink-0"
            style={{ background: course.color }}
          >
            <svg width="10" height="8" viewBox="0 0 10 8" fill="none">
              <path d="M1 4L3.5 6.5L9 1" stroke="white" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>
        )}
      </div>
    </button>
  );
}

export function CoursicleSchedule() {
  const navigate = useNavigate();
  const { setEventData, setSelectedCourse, arrivalBuffer } = useRoutine();

  const [todayCourses, setTodayCourses] = useState<CourseEvent[]>([]);
  const [scheduleLabel, setScheduleLabel] = useState('Today');
  const [selected, setSelected] = useState<CourseEvent | null>(null);

  useEffect(() => {
    const { day, courses } = getNextSchoolDayCourses();
    setScheduleLabel(day);
    setTodayCourses(courses);
    if (courses.length > 0) {
      setSelected(getNextCourse(courses));
    }
  }, []);

  const handleConfirm = () => {
    if (selected) {
      setSelectedCourse(selected);
      setEventData({
        eventTitle: `${selected.courseCode} – ${selected.courseName}`,
        location: `${selected.building} (${selected.room})`,
        startTime: selected.startTime,
        arrivalPreference: arrivalBuffer,
      });
    }
    // Navigate regardless — no classes case uses default event data
    navigate('/timeline');
  };

  const today = new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });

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
            <div className="flex items-center gap-2 mb-1">
              <GraduationCap className="w-4 h-4" style={{ color: 'var(--tempo-accent)' }} />
              <span className="text-xs font-medium" style={{ color: 'var(--tempo-accent)' }}>Coursicle · LMU</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight" style={{ color: 'var(--tempo-text)' }}>
              {scheduleLabel}'s Schedule
            </h1>
            <p className="text-sm mt-1" style={{ color: 'var(--tempo-text-muted)' }}>{today}</p>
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

      <div className="flex-1 px-6 py-6 space-y-4 overflow-y-auto">

        {todayCourses.length === 0 ? (
          <Card>
            <div className="flex flex-col items-center py-4 text-center">
              <Calendar className="w-10 h-10 mb-3" style={{ color: 'var(--tempo-text-dim)' }} />
              <p className="font-semibold mb-1" style={{ color: 'var(--tempo-text)' }}>No upcoming classes found</p>
              <p className="text-sm" style={{ color: 'var(--tempo-text-muted)' }}>
                Your schedule appears to be clear. Enjoy the break!
              </p>
            </div>
          </Card>
        ) : (
          <>
            {/* Course list */}
            <div>
              <p className="text-xs font-medium mb-3 px-1" style={{ color: 'var(--tempo-text-muted)' }}>
                TAP TO SELECT YOUR NEXT COMMITMENT
              </p>
              <div className="space-y-3">
                {todayCourses.map((course) => (
                  <CourseCard
                    key={course.id}
                    course={course}
                    isSelected={selected?.id === course.id}
                    isNext={selected?.id === course.id && getNextCourse(todayCourses)?.id === course.id}
                    onSelect={() => setSelected(course)}
                  />
                ))}
              </div>
            </div>

            {/* Selected summary pill */}
            {selected && (
              <div
                className="rounded-2xl p-4 flex items-center gap-3"
                style={{ background: 'var(--tempo-accent-bg)', border: '1px solid var(--tempo-border-md)' }}
              >
                <div
                  className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
                  style={{ background: selected.color }}
                >
                  <Clock className="w-4 h-4 text-white" />
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-semibold truncate" style={{ color: 'var(--tempo-text)' }}>
                    {selected.courseCode} at {formatCourseTime(selected.startTime)}
                  </p>
                  <p className="text-xs" style={{ color: 'var(--tempo-text-muted)' }}>
                    {selected.building} · {arrivalBuffer === '0' ? 'On time' : `${arrivalBuffer} min early`}
                  </p>
                </div>
              </div>
            )}
          </>
        )}

        {/* Source note */}
        <div className="flex items-center gap-2 px-1">
          <RefreshCw className="w-3 h-3" style={{ color: 'var(--tempo-text-dim)' }} />
          <span className="text-xs" style={{ color: 'var(--tempo-text-dim)' }}>
            Schedule synced from Coursicle · LMU Spring 2026
          </span>
        </div>
      </div>

      {/* CTA */}
      <div className="px-6 pb-8 pt-4" style={{ borderTop: '1px solid var(--tempo-border)' }}>
        <button
          onClick={handleConfirm}
          disabled={!selected && todayCourses.length > 0}
          className="w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-95 flex items-center justify-center gap-2 disabled:opacity-40"
          style={{ background: 'var(--tempo-accent)', color: '#ffffff' }}
        >
          Build my morning plan <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
