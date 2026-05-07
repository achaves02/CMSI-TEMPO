# TEMPO — How to Run the App

## Prerequisites
- Node.js 18+ installed ([download](https://nodejs.org))
- A terminal (Terminal on Mac, or VS Code terminal)

## Steps

### 1. Open a terminal and navigate to this folder
```bash
cd "CMSI - Project/tempo-export"
```

### 2. Install dependencies
```bash
npm install
```
This takes 1–2 minutes the first time.

### 3. Start the app
```bash
npm run dev
```

### 4. Open in browser
Visit: **http://localhost:5173**

For best results, open Chrome DevTools (F12) → toggle device toolbar → select iPhone 14 Pro or similar.

---

## What's been done
- Fixed all Figma export issues (index.html, main.tsx, package.json)
- Full dark-mode Oura-inspired redesign across all 7 screens
- Global state management (RoutineContext) connecting all screens
- Wake-up time calculator working end-to-end
- Traffic adjustment flow working

## What's next
- Connect to Google Calendar API (pull real class times from Coursicle → Google Cal)
- Supabase backend for saving routines across sessions
- Real commute time from Google Maps API
