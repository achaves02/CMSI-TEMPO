# TEMPO - Quick Start Guide

## For Claude (or any AI assistant)

This is a React + TypeScript + Tailwind CSS mobile app prototype built in Figma Make.

### What's Working
✅ All 7 screens implemented and routing configured
✅ AI-powered morning routine parsing
✅ Wake-up time calculation logic
✅ Mobile-first responsive design
✅ Complete UI component library (shadcn/ui)

### What Needs Work
❌ Backend integration (no database/API yet)
❌ Real authentication (OAuth flows are UI-only)
❌ Calendar API integration
❌ Push notifications
❌ Traffic API integration
❌ State persistence (no local storage or database)

---

## Project Context

**App Name**: TEMPO
**Tagline**: "Day-to-Day companion"
**Purpose**: Help users manage daily routines by calculating optimal wake-up times

### Core Logic
The app works **backwards from calendar events**:

1. User sets up morning routine:
   - Breakfast duration (e.g., 30 min)
   - Getting ready time (e.g., 45 min)
   - Additional activities in natural language (e.g., "10 minutes to check my phone")

2. User adds calendar event:
   - Event time (e.g., 9:00 AM meeting)
   - Location
   - Commute time (e.g., 20 min)

3. App calculates wake-up time:
   ```
   wakeUpTime = eventTime - commute - gettingReady - breakfast - parsedActivities
   ```

4. App displays timeline and sends notifications

---

## Key Files to Understand

### 1. `src/app/routes.tsx`
- Routing configuration
- Entry point is `/` (Login screen)

### 2. `src/app/components/RoutineSetup.tsx`
- **Most complex component**
- Contains `parseRoutineDescription()` function
- AI parsing logic for natural language input
- Wake-up time calculation

### 3. `src/app/components/MorningTimeline.tsx`
- Visual timeline display
- Shows calculated schedule

### 4. `src/styles/theme.css`
- Tailwind CSS custom tokens
- Design system variables

---

## How to Continue Development

### Option 1: Keep Current Stack
Continue with React + add backend:
1. Set up **Supabase** (recommended):
   - User authentication
   - Database for routines & events
   - Realtime subscriptions

2. Integrate APIs:
   - Google Calendar API
   - Google Maps API (traffic)
   - Push notifications (OneSignal, Firebase)

### Option 2: Go Full-Stack
Convert to a full-stack framework:
- **Next.js** (React + API routes)
- **Remix** (React + loaders/actions)
- Keep current components, add server code

### Option 3: Mobile Native
Convert to React Native:
- Reuse 80% of component logic
- Add native notifications
- Add native calendar access
- Better mobile performance

---

## Common Tasks

### Add a new screen
1. Create component in `src/app/components/NewScreen.tsx`
2. Add route in `src/app/routes.tsx`
3. Add navigation button in relevant component

### Modify the AI parsing
Edit `parseRoutineDescription()` in `src/app/components/RoutineSetup.tsx`

### Change styling
- Global styles: `src/styles/theme.css`
- Component styles: Use Tailwind classes inline

### Add a UI component
- Check `src/app/components/ui/` first
- Most common components already included (shadcn/ui)

---

## Known Issues from Figma Make

### 1. Image Imports
```tsx
// Current (Figma Make):
import img from "figma:asset/abc123.png"

// Need to change to:
import img from "./assets/abc123.png"
```

### 2. No Standard Entrypoint
- Figma Make uses `__figma__entrypoint__.ts`
- For standard React, create `src/main.tsx`:

```tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './app/App'
import './styles/index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

### 3. No index.html
Create in project root:

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>TEMPO</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

---

## File Structure Overview

```
tempo-export/
├── README.md                          ← Full documentation
├── COMPONENT-GUIDE.md                 ← Component reference
├── QUICK-START.md                     ← This file
├── architecture-documentation.html    ← Technical specs
├── package.json                       ← Dependencies
├── vite.config.ts                     ← Build config
├── postcss.config.mjs                 ← PostCSS config
└── src/
    ├── app/
    │   ├── App.tsx                    ← Main app component
    │   ├── routes.tsx                 ← Router config
    │   └── components/
    │       ├── Login.tsx              ← 7 main screens
    │       ├── WelcomeScreen.tsx
    │       ├── RoutineSetup.tsx       ← AI parsing logic here
    │       ├── CalendarEvent.tsx
    │       ├── MorningTimeline.tsx
    │       ├── TrafficNotification.tsx
    │       ├── MorningReminder.tsx
    │       ├── RootLayout.tsx
    │       ├── ui/                    ← shadcn/ui components (50+)
    │       └── figma/
    │           └── ImageWithFallback.tsx
    └── styles/
        ├── tailwind.css               ← Tailwind imports
        ├── index.css                  ← Global styles
        ├── fonts.css                  ← Font imports
        └── theme.css                  ← Design tokens
```

---

## Dependencies Summary

**Core**:
- react 18.3.1
- react-router 7.13.0
- tailwindcss 4.1.12
- vite 6.3.5

**UI**:
- @radix-ui/* (accordion, dialog, dropdown, etc.)
- lucide-react (icons)
- motion (animations)

**Forms**:
- react-hook-form 7.55.0

**Utilities**:
- date-fns (date manipulation)
- clsx, tailwind-merge (class merging)

**See `package.json` for full list**

---

## State Management

Currently **no global state management**. Each component uses local `useState`.

### Recommended additions:
- **React Context** for user/routine data
- **React Query** for server data
- **Zustand** or **Jotai** for global state
- **localStorage** for offline persistence

---

## Testing Recommendations

Currently **no tests**.

### Should add:
- **Vitest** (unit tests)
- **React Testing Library** (component tests)
- **Playwright** (E2E tests)

**Critical to test**:
- `parseRoutineDescription()` in RoutineSetup.tsx
- Wake-up time calculation logic
- Route navigation flows

---

## Deployment Options

### Frontend Only (Current State):
- **Vercel** ⭐ (easiest, Vite support)
- **Netlify**
- **Cloudflare Pages**
- **GitHub Pages**

### Full-Stack (With Backend):
- **Vercel** (Next.js)
- **Fly.io** (Any stack)
- **Railway** (Any stack)
- **AWS Amplify**

### Mobile:
- **Expo** (React Native)
- **Capacitor** (wrap this web app)

---

## Questions to Ask the User

When continuing development with Claude:

1. **Backend preference**?
   - Supabase (easiest)
   - Firebase
   - Custom backend (Node.js, Python, etc.)

2. **Authentication priority**?
   - Start with email/password
   - OAuth (Google, Apple) first
   - Both

3. **Calendar integration**?
   - Google Calendar only
   - Apple Calendar too
   - Custom calendar system

4. **Notification system**?
   - Web push notifications
   - Email notifications
   - SMS (Twilio)
   - Native mobile notifications

5. **Traffic data**?
   - Google Maps API
   - Waze API
   - Mock data for now

---

## Estimated Work Remaining

**To MVP (Minimum Viable Product)**:
- 📅 Backend setup: 4-6 hours
- 🔐 Authentication: 3-4 hours
- 📆 Calendar integration: 4-6 hours
- 🔔 Notifications: 4-6 hours
- 🚗 Traffic integration: 3-4 hours
- 🧪 Testing: 6-8 hours
- 🚀 Deployment: 2-3 hours

**Total**: ~26-37 hours of development

---

**Last Updated**: 2026-04-09
**Export Source**: Figma Make
**Status**: Frontend prototype complete, backend needed
