# TEMPO - Day-to-Day Companion

A mobile-first scheduling and routine management app built with React, TypeScript, and Tailwind CSS.

## Overview

TEMPO helps users manage their daily routines and schedule by:
- Intelligently calculating optimal wake-up times based on calendar events
- Parsing natural language routine descriptions to extract time-based activities
- Working backwards from event times to ensure users are never late
- Providing visual timeline views of morning routines
- Sending timely notifications for traffic delays and morning reminders

## Project Structure

```
tempo-export/
├── src/
│   ├── app/
│   │   ├── App.tsx                    # Main app component
│   │   ├── routes.tsx                 # React Router configuration
│   │   └── components/
│   │       ├── Login.tsx              # Login/signup screen with OAuth
│   │       ├── WelcomeScreen.tsx      # Welcome screen with app intro
│   │       ├── RoutineSetup.tsx       # Morning routine configuration
│   │       ├── CalendarEvent.tsx      # Calendar event management
│   │       ├── MorningTimeline.tsx    # Vertical timeline UI
│   │       ├── TrafficNotification.tsx # Traffic delay warnings
│   │       ├── MorningReminder.tsx    # Morning reminder notifications
│   │       ├── RootLayout.tsx         # Root layout wrapper
│   │       ├── ui/                    # shadcn/ui components library
│   │       └── figma/
│   │           └── ImageWithFallback.tsx
│   └── styles/
│       ├── tailwind.css               # Tailwind imports
│       ├── index.css                  # Global styles
│       ├── fonts.css                  # Font imports
│       └── theme.css                  # Theme tokens
├── package.json                       # Dependencies
└── architecture-documentation.html    # Full technical specs
```

## Key Features

### 1. Seven Main Screens
- **Login/Signup**: Google/Apple OAuth + email/password authentication
- **Welcome Screen**: App introduction and onboarding
- **Routine Setup**: Configure morning activities with AI parsing
- **Calendar Events**: Manage daily events
- **Morning Timeline**: Visual timeline of morning routine
- **Traffic Notifications**: Real-time delay warnings
- **Morning Reminders**: Wake-up notifications

### 2. AI-Powered Routine Parsing
The app intelligently extracts time-based activities from natural language:
- "10 minutes to check my phone" → extracts 10 minutes
- "45 min breakfast" → extracts 45 minutes
- "30 minutes getting ready" → extracts 30 minutes
- Recognizes various "getting ready" keywords (shower, prepare, dress, etc.)

### 3. Smart Wake-Up Calculation
- Works backwards from calendar event times
- Factors in: breakfast duration + getting ready time + parsed activities + commute time
- Ensures users are never late

## Technology Stack

- **React 18.3.1** - UI framework
- **TypeScript** - Type safety
- **React Router 7.13.0** - Navigation
- **Tailwind CSS 4.1.12** - Styling
- **Vite 6.3.5** - Build tool
- **shadcn/ui** - Component library (Radix UI + Tailwind)
- **Lucide React** - Icons
- **date-fns** - Date manipulation
- **Motion (Framer Motion)** - Animations

## Important Notes for Development

### Figma Make Specific Code
This project was built in Figma Make and contains some environment-specific configurations:

1. **Image Imports**: Uses `figma:asset/` scheme for images
   ```tsx
   // Replace with standard imports:
   import img from "figma:asset/abc123.png"  // Figma Make
   import img from "./assets/abc123.png"      // Standard React
   ```

2. **No Standard Vite Entrypoint**:
   - Figma Make uses `__figma__entrypoint__.ts` (auto-generated)
   - For standard React, create a `main.tsx` or `index.tsx` entrypoint

3. **Imports Directory**: The `src/imports/` folder may contain Figma-specific assets

### To Run as a Standard React App

You'll need to:

1. **Create a standard entrypoint** (`src/main.tsx`):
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

2. **Create an `index.html`**:
   ```html
   <!DOCTYPE html>
   <html lang="en">
     <head>
       <meta charset="UTF-8" />
       <meta name="viewport" content="width=device-width, initial-scale=1.0" />
       <title>TEMPO - Day-to-Day Companion</title>
     </head>
     <body>
       <div id="root"></div>
       <script type="module" src="/src/main.tsx"></script>
     </body>
   </html>
   ```

3. **Update Vite config** (`vite.config.ts`):
   ```ts
   import { defineConfig } from 'vite'
   import react from '@vitejs/plugin-react'
   import tailwindcss from '@tailwindcss/vite'

   export default defineConfig({
     plugins: [react(), tailwindcss()],
   })
   ```

4. **Fix any `figma:asset/` imports** - Replace with standard relative paths

5. **Install dependencies**:
   ```bash
   pnpm install
   # or npm install
   ```

6. **Run dev server**:
   ```bash
   pnpm dev
   # or npm run dev
   ```

## Routing Structure

The app uses React Router with the following routes:
- `/` - Login screen (entry point)
- `/welcome` - Welcome screen
- `/routine-setup` - Routine configuration
- `/calendar` - Calendar events
- `/timeline` - Morning timeline view
- `/traffic-notification` - Traffic alerts
- `/morning-reminder` - Morning reminders

## Next Steps for Development

### Backend Integration (Recommended: Supabase)
- User authentication (Google, Apple, Email/Password)
- Store user routines and preferences
- Manage calendar events
- Handle notification scheduling

### Features to Implement
- Real traffic API integration (Google Maps, Waze)
- Calendar API integration (Google Calendar, Apple Calendar)
- Push notification system
- AI/ML for learning user patterns
- Time zone support
- Recurring events handling

### UI/UX Enhancements
- Dark mode
- Accessibility improvements
- Haptic feedback (mobile)
- Onboarding tutorial
- Settings screen

## Architecture Documentation

See `architecture-documentation.html` for comprehensive technical specifications including:
- Detailed component descriptions
- Data flow diagrams
- State management approach
- API integration patterns
- Deployment considerations

## License

This is a prototype application. Update with your license as needed.

---

**Built with Figma Make** - Exported on 2026-04-09
