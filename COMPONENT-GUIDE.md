# TEMPO Component Guide

Quick reference for all components in the TEMPO app.

## Core App Components

### Login.tsx
**Path**: `src/app/components/Login.tsx`
**Purpose**: Authentication screen with multiple login options
**Features**:
- Google OAuth button
- Apple OAuth button
- Email/password login form
- "Create account" signup flow
- Mobile-optimized layout
- TEMPO branding and tagline

**Navigation**: Entry point → navigates to `/welcome` after login

---

### WelcomeScreen.tsx
**Path**: `src/app/components/WelcomeScreen.tsx`
**Purpose**: Onboarding screen introducing the app
**Features**:
- App title and tagline
- Brief description of TEMPO's capabilities
- "Get Started" button
- Clean, minimal mobile design

**Navigation**: `/welcome` → navigates to `/routine-setup`

---

### RoutineSetup.tsx
**Path**: `src/app/components/RoutineSetup.tsx`
**Purpose**: Configure morning routine preferences
**Features**:
- **Breakfast duration input** (minutes)
- **Getting ready time input** (minutes)
- **Morning routine description** (natural language textarea)
  - AI parsing of time-based activities
  - Extracts durations like "10 minutes to check phone"
  - Recognizes keywords: shower, prepare, dress, ready, etc.
- Wake-up time calculation logic
  - Works backwards from calendar event time
  - Formula: `wakeUpTime = eventTime - (breakfast + gettingReady + parsedActivities + commute)`
- Clean timeline description output
- "Save Routine" button

**Key Function**: `parseRoutineDescription(description: string)`
- Returns array of `{ activity: string, minutes: number }`
- Intelligent pattern matching for time expressions
- Fixed breakfast ordering logic

**Navigation**: `/routine-setup` → navigates to `/calendar`

---

### CalendarEvent.tsx
**Path**: `src/app/components/CalendarEvent.tsx`
**Purpose**: Manage calendar events and appointments
**Features**:
- Event title input
- Location input
- Date and time picker
- Commute time input (minutes)
- "Save Event" button
- Displays calculated wake-up time based on routine
- Mobile-friendly form layout

**Integration**: Uses routine data from RoutineSetup to calculate wake times

**Navigation**: `/calendar` → navigates to `/timeline`

---

### MorningTimeline.tsx
**Path**: `src/app/components/MorningTimeline.tsx`
**Purpose**: Visual vertical timeline of morning routine
**Features**:
- Timeline view with time markers
- Activity cards with:
  - Time (e.g., "6:30 AM")
  - Activity name (e.g., "Breakfast", "Getting Ready")
  - Duration badges
- Visual progress indicators
- Smooth scrolling
- Mobile-optimized vertical layout

**Display Format**:
```
🌅 6:30 AM - Good morning! Time to start your day
🍳 6:45 AM - Breakfast (30 min)
🚿 7:15 AM - Getting Ready (45 min)
📱 8:00 AM - Check phone (10 min)
🚗 8:10 AM - Commute
```

**Navigation**: `/timeline`

---

### TrafficNotification.tsx
**Path**: `src/app/components/TrafficNotification.tsx`
**Purpose**: Display traffic delay warnings
**Features**:
- Alert icon and header
- Traffic delay information
- Suggested departure time adjustment
- Route details
- "View Route" and "Dismiss" buttons
- Prominent mobile notification design
- Color-coded alert styling

**Example**:
```
⚠️ Traffic Alert
15-minute delay on your usual route
Leave by 7:45 AM instead of 8:00 AM
```

**Navigation**: `/traffic-notification`

---

### MorningReminder.tsx
**Path**: `src/app/components/MorningReminder.tsx`
**Purpose**: Wake-up reminder notification screen
**Features**:
- Wake-up time display (large, prominent)
- Event information (title, time, location)
- Timeline preview
- "Snooze" and "I'm Up" buttons
- Full-screen mobile notification design
- Morning-themed styling

**Example**:
```
🌅 Good Morning!
Wake up at 6:30 AM

Team Meeting at 9:00 AM
123 Main St, Conference Room A
```

**Navigation**: `/morning-reminder`

---

### RootLayout.tsx
**Path**: `src/app/components/RootLayout.tsx`
**Purpose**: Root layout wrapper for all routes
**Features**:
- Provides consistent layout structure
- Mobile viewport container
- Centers content on larger screens
- Applies global styling
- React Router Outlet for nested routes

---

## Utility Components

### ImageWithFallback.tsx
**Path**: `src/app/components/figma/ImageWithFallback.tsx`
**Purpose**: Image component with error handling
**Features**:
- Displays placeholder on image load failure
- Consistent with Figma Make patterns
- Props match standard `<img>` element

**Usage**:
```tsx
import { ImageWithFallback } from './components/figma/ImageWithFallback'

<ImageWithFallback src="path/to/image.png" alt="Description" />
```

---

## UI Component Library

### Path: `src/app/components/ui/`

Pre-built shadcn/ui components (Radix UI + Tailwind):
- `accordion.tsx` - Collapsible content sections
- `alert.tsx` / `alert-dialog.tsx` - Alert messages and dialogs
- `avatar.tsx` - User profile images
- `badge.tsx` - Small status indicators
- `button.tsx` - Interactive buttons
- `calendar.tsx` - Date picker calendar
- `card.tsx` - Content containers
- `checkbox.tsx` - Checkboxes
- `dialog.tsx` - Modal dialogs
- `dropdown-menu.tsx` - Dropdown menus
- `form.tsx` - Form components (react-hook-form integration)
- `input.tsx` - Text inputs
- `label.tsx` - Form labels
- `select.tsx` - Dropdown selects
- `separator.tsx` - Visual dividers
- `switch.tsx` - Toggle switches
- `tabs.tsx` - Tabbed content
- `textarea.tsx` - Multi-line text inputs
- And many more...

**Documentation**: [shadcn/ui docs](https://ui.shadcn.com/)

---

## Routing Configuration

### Path: `src/app/routes.tsx`

Defines all app routes using React Router 7:

```tsx
{
  path: "/",
  element: <RootLayout />,
  children: [
    { index: true, element: <Login /> },
    { path: "welcome", element: <WelcomeScreen /> },
    { path: "routine-setup", element: <RoutineSetup /> },
    { path: "calendar", element: <CalendarEvent /> },
    { path: "timeline", element: <MorningTimeline /> },
    { path: "traffic-notification", element: <TrafficNotification /> },
    { path: "morning-reminder", element: <MorningReminder /> },
  ],
}
```

---

## State Management Notes

Currently using **local component state** with `useState`.

### Recommended for Production:
- **React Context** for global state (user data, routine settings)
- **Zustand** or **Jotai** for simpler state management
- **React Query** for server state (calendar events, user data)
- **Local Storage** for persistence (routine preferences)

### Data Flow:
1. RoutineSetup → stores routine preferences
2. CalendarEvent → uses routine data to calculate wake times
3. MorningTimeline → displays calculated timeline
4. Notifications → triggered based on timeline

---

## AI Parsing Logic

### Location: `RoutineSetup.tsx`

The `parseRoutineDescription` function intelligently extracts time-based activities:

```typescript
function parseRoutineDescription(description: string): ParsedActivity[] {
  // Matches patterns like:
  // "10 minutes to check my phone"
  // "45 min breakfast"
  // "30 minutes getting ready"

  const patterns = [
    /(\d+)\s*(?:min|minute|minutes)\s+(?:to\s+|for\s+)?(.+?)(?:\.|,|$)/gi,
    /(\d+)\s*(?:min|minute|minutes)\s+(.+?)(?:\.|,|$)/gi,
  ]

  // Breakfast keyword detection
  const breakfastKeywords = ['breakfast', 'eat', 'meal']

  // Getting ready keyword detection
  const gettingReadyKeywords = [
    'shower', 'prepare', 'dress', 'ready', 'get ready',
    'getting ready', 'bathroom', 'hygiene', 'routine'
  ]

  // ... parsing logic ...
}
```

**Smart Features**:
- Recognizes multiple time formats
- Categorizes activities (breakfast, getting ready, other)
- Prevents duplicate counting
- Cleans up activity descriptions
- Handles natural language variations

---

## Mobile-First Design

All components are designed mobile-first:
- Max width container (`max-w-md`)
- Centered on desktop
- Touch-friendly button sizes
- Vertical scrolling layouts
- Responsive typography
- Mobile-optimized spacing

**Breakpoint**: Optimized for 375px - 428px (iPhone/Android standard sizes)

---

## Color Scheme

Using Tailwind CSS with custom theme tokens (see `src/styles/theme.css`):
- Primary: Blue/Indigo for main actions
- Success: Green for confirmations
- Warning: Orange/Yellow for alerts
- Danger: Red for critical actions
- Neutral: Gray scale for text and backgrounds

---

## Icons

Using **Lucide React** icon library:

```tsx
import { Calendar, Clock, MapPin, Bell, Coffee } from 'lucide-react'
```

Common icons in TEMPO:
- `Calendar` - Calendar events
- `Clock` - Time indicators
- `MapPin` - Locations
- `Bell` - Notifications
- `Coffee` - Morning routine
- `Car` - Commute/traffic

---

## Next Integration Points

When adding backend functionality, these components need updates:

1. **Login.tsx**:
   - Hook up OAuth providers (Google, Apple)
   - Add email/password authentication
   - Session management

2. **RoutineSetup.tsx**:
   - Save routine to database
   - Load existing routine on mount
   - Sync across devices

3. **CalendarEvent.tsx**:
   - Integrate with Google Calendar API
   - Fetch existing events
   - Two-way sync

4. **MorningReminder.tsx** / **TrafficNotification.tsx**:
   - Push notification system
   - Background job scheduling
   - Real-time traffic data (Google Maps API, Waze API)

---

**Last Updated**: 2026-04-09
