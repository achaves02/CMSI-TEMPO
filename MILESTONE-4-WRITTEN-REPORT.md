# TEMPO — Day-to-Day Companion
## Milestone 4 Written Report: Final Presentation
### CMSI — Ubiquitous Computing
### May 2026

---

## 1. Introduction

This report documents the final milestone of TEMPO, a mobile-first scheduling and routine management application developed for the CMSI Ubiquitous Computing course. Milestone 4 represents the culmination of the semester: a complete prototype demonstration, a reflective account of the design and engineering decisions made, and a synthesis of the course's core ideas as they relate to the application.

TEMPO is built around a single, deceptively simple insight: most people do not struggle to know *where* they need to be — they struggle to know *when they need to start getting ready*. Existing calendar apps tell you when an event starts; TEMPO works backwards from that event to tell you when to wake up. It factors in your personal morning routine, real-time traffic data, and natural language activity descriptions to calculate an optimal alarm time automatically.

This milestone covers four areas:

1. A summary of what was built across the semester and the current functional state of the application
2. An analysis of feasible improvements and a prioritized development roadmap
3. A semester-long learning summary connecting course theory to application design
4. A deep dive into the author's favorite course topic: accelerometers and step counting

---

## 2. Core System Overview

### 2.1 What Was Built

TEMPO was prototyped as a frontend-complete React/TypeScript single-page application. All seven application screens were built and are functional. Navigation between screens is implemented via React Router. The application was originally developed inside Figma Make and exported as a standard Vite project.

**Seven Screens:**

| # | Screen | Description |
|---|--------|-------------|
| 1 | Login/Signup | Google/Apple OAuth UI + email/password form |
| 2 | Welcome | Onboarding introduction to the app |
| 3 | Routine Setup | Natural language input for morning activities |
| 4 | Calendar Events | Manual event entry with time and location |
| 5 | Morning Timeline | Visual vertical timeline of the morning |
| 6 | Traffic Notification | Real-time delay alerts |
| 7 | Morning Reminder | Wake-up notification screen |

### 2.2 The Core Algorithm

The application's most distinctive feature is its backward-planning wake-up calculation. Given a calendar event, TEMPO computes:

```
Wake-up time = Event start time
             − Commute time (with traffic buffer)
             − Getting-ready time
             − Breakfast duration
             − All other morning activities (parsed from routine)
             − Safety buffer
```

This is what the course defines as **proactive context-aware behavior**: the system acts on the user's behalf before the user thinks to ask.

### 2.3 AI-Powered Routine Parsing

The Routine Setup screen accepts natural language input and extracts time durations using pattern matching and keyword recognition:

- "10 minutes to check my phone" → 10 minutes, activity: phone check
- "45 min breakfast" → 45 minutes, activity: breakfast
- "shower for about 20 minutes" → 20 minutes, activity: getting ready

The parser recognizes time expressions (digits + unit), activity keywords (shower, breakfast, dress, prepare, exercise), and semantic categories that map to morning routine phases.

### 2.4 Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| UI Framework | React | 18.3.1 |
| Language | TypeScript | 5.x |
| Routing | React Router | 7.13.0 |
| Styling | Tailwind CSS | 4.1.12 |
| Build Tool | Vite | 6.3.5 |
| Component Library | shadcn/ui (Radix UI) | latest |
| Icons | Lucide React | latest |
| Date Utilities | date-fns | latest |
| Animations | Motion (Framer Motion) | latest |

### 2.5 What Is Not Yet Built (Backend Layer)

The prototype is frontend-only. The following capabilities are not implemented:

| Missing Component | Impact |
|------------------|--------|
| User authentication | OAuth UI exists but doesn't connect to any provider |
| Database | Routine data resets on every session |
| Google Calendar API | Events are entered manually by the user |
| Traffic API | Traffic delay shown is hardcoded/static |
| Push notifications | Morning Reminder screen exists but cannot fire in background |
| Global state management | Data does not flow persistently between screens |

### 2.6 Project Statistics

- React components: 65+ files
- Lines of code: approximately 8,000
- UI components (shadcn/ui): 50+
- Dependencies: 40+ packages
- TypeScript coverage: 100%
- Screens: 7 complete

---

## 3. Feasible Improvements and Development Roadmap

### 3.1 Tier 1 — High Impact, Low Effort

These improvements build directly on existing frontend scaffolding and could be completed with minimal new architectural work.

**3.1.1 Supabase Authentication and Database**

All seven UI screens exist. User authentication requires only connecting the existing OAuth buttons (Google, Apple) to a Supabase auth provider. Once auth is in place, routine data and calendar events can be stored in a PostgreSQL database. Supabase provides real-time subscriptions, which would allow the Timeline screen to update automatically when a routine changes.

*Estimated effort: 6–8 hours*

**3.1.2 Navigation State Flow**

Currently each screen is stateless — data entered on the Routine Setup screen is not available on the Timeline screen. A partial React Context implementation already exists (`RoutineContext.tsx`) but is not connected across all screens. This is a plumbing task, not a design task.

*Estimated effort: 3–4 hours*

**3.1.3 Google Maps Traffic API**

The TrafficNotification screen renders correctly with static data. Replacing static commute times with a live Google Maps Directions API call requires passing a departure address + event location → receiving real-time duration estimates including traffic.

*Estimated effort: 4–5 hours*

### 3.2 Tier 2 — Medium Effort, High Value

**3.2.1 Google Calendar API Integration**

Reading events from the user's actual calendar would eliminate manual event entry entirely. Implementation requires Google OAuth scope expansion (beyond basic sign-in), API key configuration, and a data mapping layer to convert Google Calendar event format into TEMPO's internal event model.

*Estimated effort: 8–10 hours*

**3.2.2 Web Push Notifications**

The Morning Reminder screen visually exists. To make it functional, a service worker must be registered in the browser, and a notification scheduler must fire at the computed wake-up time, even if the user's browser is closed. On mobile web, this has significant limitations — native app behavior would require React Native migration.

*Estimated effort: 5–8 hours*

### 3.3 Tier 3 — Future Vision (Mobile Migration Required)

**3.3.1 Apple Watch / HealthKit Integration**

Reading sleep data from HealthKit would allow TEMPO to detect when a user actually woke up, not just when the alarm fired. This is the bridge between explicit (user sets alarm) and implicit (system detects wake state) interaction — a core distinction from Week 6 of the course.

**3.3.2 Accelerometer-Based Wake Detection**

Instead of a fixed alarm time, the system monitors accelerometer variance. Low variance = sleep state. A sharp spike (user sitting up, rolling over, or leaving bed) = waking up. TEMPO would then recalculate the timeline from actual wake time vs. scheduled wake time and quietly adjust the morning schedule. This is Human Activity Recognition applied to TEMPO's core problem.

*Both require React Native + Expo + HealthKit bridge*

---

## 4. Semester Learning Summary

### 4.1 Weeks 1–3: The Foundation of Ubiquitous Computing

The course opened with Mark Weiser's foundational 1991 vision: *"The most profound technologies are those that disappear. They weave themselves into the fabric of everyday life until they are indistinguishable from it."*

Weiser proposed three scales of ubicomp devices: **tabs** (small, worn — smartphones, smartwatches), **pads** (medium — tablets), and **boards** (large — smart displays, interactive walls). This framing helped establish that ubiquitous computing is not defined by a form factor but by a relationship between technology and human attention.

**Calm Technology (Weiser & Brown, 1996)** introduced the idea that technology should move fluidly between the center and periphery of attention. A good notification does not demand focus — it informs from the edge. TEMPO's design is an attempt to implement this: the morning reminder arrives before the user needs to act, surfaces exactly the information needed (leave time, traffic delay, adjusted timeline), and then fades away.

**Cognitive Load Theory (Sweller, 1988)** grounded the design rationale. Human working memory is severely limited. Manually calculating "I have a 9 AM meeting, traffic is bad, my shower takes 10 minutes, breakfast takes 20 minutes, so I need to wake up at..." is a real cognitive task that most people perform under-resourced, half-awake, and error-prone. TEMPO offloads that computation entirely.

### 4.2 Week 4: Wearables in Context — The UCPM Model

A case study on Super Bowl stadium sensors introduced the idea that sensor data is not the same as context. Accelerometers in Riddell Axiom helmets detect whether a head impact crossed a threshold — but inferring whether that impact was dangerous requires additional context (position, player history, game situation).

The **User Context Perception Model (UCPM)** formalizes this gap: there is always a distance between what sensors measure (physical signal) and what humans perceive (meaningful situation). A system that detects "high acceleration" does not automatically know whether the user is running to a meeting or exercising. Context inference requires combining multiple signals — a lesson that directly informs TEMPO's future sensor fusion ambitions.

### 4.3 Week 5: Context-Aware Computing

Dey and Abowd's **5 Dimensions of Context** provided a practical vocabulary:

1. **Time** — what time is it?
2. **Location** — where is the user?
3. **Activity** — what is the user doing?
4. **Individuality** — who is this specific user?
5. **Relations** — what people or objects are nearby?

TEMPO currently uses four of five: time (event scheduling), location (traffic routing), activity (morning routine phase tracking), and individuality (each user's personal routine preferences). The fifth dimension — relations — could be added by detecting whether a user is traveling with others or carpooling, which would change the departure time calculation.

Peer projects from this week demonstrated the breadth of context-aware applications: GEMME (a health-tracking earring), a workout rep counter using Apple Watch IMU data, and a Smart Bus Window using GPS and light sensors for transit AR.

### 4.4 Week 6: Implicit Interaction

A central insight from this week: **implicit interaction** describes *"actions not primarily aimed at interacting with a computerized system but nevertheless captured and interpreted by it."*

TEMPO's current design is predominantly explicit: the user consciously types their routine into a text field. The future vision is implicit: the system observes the user's phone, watch, and location sensors to learn their routine from behavior — not from what they say, but from what they do. After two weeks of usage, TEMPO should know that the user always takes 18 minutes in the shower on Mondays. It should learn this without being told.

Context-aware systems also raise **privacy risks** discussed in this week: every implicit interaction produces behavioral data. TEMPO would need explicit privacy controls, local-first data storage options, and transparent explanations of what is being inferred.

### 4.5 Weeks 8–9: Sensors and Data Acquisition

The technical core of the course: what sensors are, how they work, and how raw sensor output is turned into usable data.

A **sensor** is a device that receives a physical stimulus and produces an electrical signal that can be amplified and processed. Sensors are classified as:

- Contact vs. Noncontact
- Passive vs. Active
- Absolute vs. Relative

The **accelerometer** (the course's most detailed case study, and this author's favorite topic — covered in full in Section 5) measures force applied to a mass using capacitive MEMS technology. A **gyroscope** measures angular velocity via the Coriolis effect, with voltage proportional to rotation rate across three axes.

Modern smartphones contain: accelerometer, gyroscope, magnetometer, proximity sensor, ambient light sensor, GPS, microphone, camera, barometer, and fingerprint sensor. This sensor stack is the foundation on which all ubicomp applications run.

The key principle of Week 9: *sensors don't answer "why?" — they answer "what happened?"* Turning raw numbers into meaningful human context requires the pipeline described in the next section.

### 4.6 Weeks 10–11: Human Activity Recognition

The **Activity Recognition Chain (ARC)** is the standard pipeline for converting raw sensor data into activity labels:

1. **Signal acquisition** — raw sensor readings at defined sample rate
2. **Pre-processing** — noise filtering, normalization, outlier removal
3. **Segmentation** — dividing the continuous stream into fixed-size windows (e.g., 2-second windows with 50% overlap)
4. **Feature extraction** — computing statistical and frequency-domain features per window
5. **Classification** — mapping feature vectors to activity labels (walking, running, sitting, etc.)

Typical HAR datasets cover: walking, stair climbing (up and down), jogging, sitting, standing, and lying. **Generalizability** is the central challenge: systems trained in controlled lab settings often degrade significantly when deployed. The same person walking on a treadmill versus outdoors produces subtly different signals.

**Feature types:**
- **Time domain:** mean, standard deviation, min/max, signal magnitude area
- **Frequency domain:** dominant frequency, spectral energy per band
- **Correlation-based:** cross-axis correlation (changes significantly between activity classes)

The **feature explosion problem** — with 3 axes, multiple sensors, and multiple feature types, feature vectors easily exceed 100 dimensions. Machine learning models (Random Forest, SVM, deep learning) are used to select and weight features, but this selection process itself requires large, representative training datasets.

### 4.7 Week 12: Wearables — Historical and Contemporary

**Definition:** wearables are electronic devices worn on the body that augment perception, enhance physical capability, or mediate interaction with digital systems.

The first wearable computer, built by Thorp and Shannon in the early 1960s, was a cigarette-pack-sized device worn in a shoe — designed to predict roulette wheel outcomes. The first wearable was built for gambling.

Contemporary wearables have matured into full ubicomp systems. The **Oura Ring** (covered in Week 15) exemplifies this: it combines a **PPG sensor** (photoplethysmography — measures blood volume changes for heart rate and HRV), a **3-axis accelerometer** (activity recognition, sleep/wake classification, motion artifact filtering), and **NTC temperature sensors** (dual sensors for skin temperature gradient estimation). From these inputs, it infers latent variables: sleep stage, recovery score, readiness, and stress — all without any user input.

### 4.8 Week 13: Real-World Deployment Failures

**Davies and Gellersen's** key contribution: context-sensing systems consistently work in lab settings and fail in deployment. The mismatch between controlled development environments and the real-world distribution of human behavior is enormous and systematically underestimated.

Applied directly to TEMPO:

> *A system like TEMPO — which infers what a user needs in the morning based on calendar events, traffic conditions, and routine preferences — could easily fail in deployment. The system assumes it has accurate, real-time data: that the calendar is up to date, that the traffic estimate is reliable, and that the user actually follows their stated routine. In practice, a last-minute meeting change might not sync in time. Traffic data might have a 10-minute lag. The user might have already left before the reminder fires.*

This analysis motivates two critical design additions in TEMPO's future work: **confidence scoring** (surfacing to the user when a recommendation is based on uncertain or stale data) and **graceful degradation** (falling back to manual override instead of failing silently).

### 4.9 Week 14: User Interface in Ubiquitous Computing

UbiComp interfaces go beyond screens. They can be embedded in the environment, worn on the body, or projected onto arbitrary surfaces.

**UbiTouch** — a thermal imaging system that detects touch on any surface with approximately 60ms latency. Demonstrates that touch interfaces are not inherently tied to glass screens.

**Heads-Up Computing** — AR glasses paired with a ring mouse, designed around the ACT-R cognitive model and perceptual load theory. The interface adapts based on what the user is cognitively engaged with, reducing visual competition during high-load tasks.

**The adaptive interface problem:** users memorize menu locations. Dynamic interfaces that hide or rearrange elements based on context break established mental models. If users cannot predict where controls will be, they lose confidence in the system. Applied to TEMPO: the morning timeline must be predictable in its structure, even as its *content* adapts to changing conditions.

### 4.10 Week 15: The Future Is Embedded

The Oura Ring represents the current state of the art in passive, embedded ubicomp: noisy physiological and motion signals in, clean latent variable estimates out. The ring does what TEMPO's long-term vision aspires to do — passively monitor context and proactively surface relevant information at exactly the right moment, without requiring conscious user input.

The complete pipeline is:
*Sense → Pre-process → Infer → Present*

This is ubiquitous computing as Weiser envisioned it in 1991: technology that disappears, not because it stops existing, but because it becomes so seamlessly integrated into daily life that it requires no deliberate attention.

---

## 5. Favorite Topic: Accelerometers and Step Counting

### 5.1 Why This Topic

Accelerometers underpin nearly every wearable application discussed in this course: step counting, fall detection, sleep staging, activity recognition, wake-up detection. Understanding how a sub-millimeter mechanical structure translates physical movement into a countable digital signal is the foundation for understanding all of it.

### 5.2 How an Accelerometer Works

A **capacitive MEMS accelerometer** (Micro-Electro-Mechanical System) is a microscopic mechanical structure fabricated on a silicon chip.

**Physical mechanism:**
1. A tiny proof mass is suspended between fixed capacitor plates by microscopic spring-like structures
2. When the device accelerates, Newton's second law (F = ma) causes the mass to deflect relative to the fixed plates
3. Deflection changes the gap between the moving mass and the fixed plates
4. Gap change → capacitance change (capacitance is inversely proportional to plate separation)
5. Capacitance change → voltage variation, measurable by the chip's electronics
6. Voltage magnitude is proportional to acceleration

This is repeated independently across three axes (X, Y, Z), giving a 3D acceleration vector at each sample. At rest on a flat surface, the Z axis reads approximately 9.8 m/s² — gravity.

### 5.3 The Step Counting Algorithm

When a person walks, each footstrike produces a characteristic acceleration spike. The body moves up and down with each step, and the accelerometer captures this as a rhythmic wave.

**Signal characteristics:**
- At rest: near-constant values (dominated by gravitational component)
- Walking: rhythmic oscillations, typical frequency 1–2 Hz
- Running: higher amplitude, higher frequency (2–3 Hz)
- Driving: low, irregular low-frequency oscillations

**Step counting pipeline:**

**Step 1 — Data collection**
Sample the accelerometer at 50–100 Hz (50–100 readings per second). Higher rates capture more detail; 50 Hz is sufficient for step counting since walking produces signals well below 10 Hz.

**Step 2 — Signal magnitude computation**
Combine X, Y, Z into a single orientation-independent magnitude:

```
SMA = sqrt(x² + y² + z²)
```

Signal Magnitude Area eliminates the need to know how the device is oriented. Whether the phone is in a pocket, bag, or held upright, the magnitude of the total acceleration vector is consistent across footstrikes.

**Step 3 — Noise filtering**
Apply a low-pass filter (cutoff: ~3 Hz) to remove high-frequency noise (phone vibrations, electrical noise) and preserve only the walking signal band. This is typically implemented as a moving average or Butterworth filter.

**Step 4 — Threshold setting**
Determine a baseline noise floor and set a threshold value above it. Steps produce peaks; non-step motion (minor adjustments, jitter) stays below the threshold.

**Step 5 — Peak detection**
Count peaks in the filtered signal that:
- Exceed the threshold
- Are separated by at least 300ms (maximum physiologically plausible step rate: ~3.3 steps/second)

Each qualifying peak = one step.

### 5.4 Why Device Placement Matters

| Placement | Challenge |
|-----------|-----------|
| Trouser pocket | Orientation varies; SMA approach is required, not per-axis analysis |
| Wrist (Apple Watch) | Arm swing contaminates signal; wrist motion ≠ foot motion |
| Ankle | Most direct signal; used in medical research applications |
| Chest | Good correlation with breathing and heart rate; useful for multi-signal fusion |
| Bag | Device rotates freely; signal quality is lower; more false positives |

The wrist placement used by Apple Watch is the most commercially dominant but technically challenging. Arm swing patterns are correlated with, but not identical to, footstrike patterns, and vary significantly between individuals.

### 5.5 How Apple Watch Does It Better: Sensor Fusion

Apple Watch does not rely on a single sensor or a simple threshold algorithm. It uses **sensor fusion** — combining multiple sensors to produce more reliable estimates:

| Sensor | Contribution |
|--------|-------------|
| Accelerometer | Step rhythm detection; basic peak counting |
| Gyroscope | Arm swing pattern; distinguishes walking from phone tapping or hand gestures |
| Barometer | Elevation change detection; differentiates stair climbing from flat walking |
| ML model | Trained on millions of labeled users; corrects for individual gait variation |

This is the Activity Recognition Chain applied at production scale. The output is not just a step count — it is a classified activity (walking, running, stair climbing, cycling) with an associated calorie estimate and a confidence score.

### 5.6 Common Failure Modes

- **Car vibration** → low-frequency oscillation can superficially resemble a slow step cadence; filtered by requiring consistent periodicity over multiple cycles
- **Phone in a bag** → jostling against other objects; mitigated by requiring rhythmic regularity (random jostling is not periodic)
- **Very slow walking** → peaks are close to threshold; threshold must be adaptive, not fixed
- **Different users** → a 6'4" person's gait and a 5'2" person's gait have different natural frequencies; personalization improves accuracy

Apple Watch uses **pedestrian dead reckoning** — combining GPS position with step count and stride length estimation — to produce a more accurate distance-traveled estimate than GPS alone in areas with poor satellite visibility (indoor environments, dense urban canyons).

### 5.7 Connection to TEMPO's Future

The most compelling future feature for TEMPO is accelerometer-based wake detection. The signal during sleep is low-variance and nearly flat. The transition from sleep to wakefulness produces a characteristic spike — the user sitting up, rolling out of bed, or standing. A classifier trained to detect this transition could trigger TEMPO's morning timeline from actual wake time rather than scheduled alarm time, enabling real-time re-optimization if the user woke early or late.

This is exactly what the Apple Watch uses to detect sleep/wake transitions for its sleep staging algorithm — the same algorithm that powers the Oura Ring's readiness score.

---

## 6. TEMPO and Ubiquitous Computing: Connections

The following table maps course concepts to TEMPO's current design and future vision:

| Course Concept | Source | TEMPO Connection |
|---------------|--------|-----------------|
| Calm Technology | Weiser & Brown, 1996 | Morning reminders arrive before action is needed; TEMPO recedes to background after setup |
| Cognitive Load Theory | Sweller, 1988 | Wake-up calculation is offloaded to the system; users are not asked to do mental arithmetic |
| 5 Dimensions of Context | Dey & Abowd | TEMPO uses time, location (traffic), activity (morning phase), and individuality (personal routine) |
| UCPM — Sensor–Perception Gap | Week 4 | Current gap: TEMPO cannot tell whether the user actually woke up at the planned time |
| Implicit Interaction | Week 6 | Current state is explicit; future vision is implicit (accelerometer detects waking, routine adapts) |
| Sensor Fusion | Weeks 8–9 | Future: Apple Watch accelerometer + GPS + calendar data produces smarter wake predictions |
| HAR / Step Counting | Weeks 10–11 | Future: detect commute mode (walking vs. driving vs. transit) to adjust departure time estimates |
| Real-World Deployment Failures | Davies & Gellersen | TEMPO assumes perfect data; needs confidence scoring and graceful degradation |
| Context-Adaptive UI | Week 14 | Timeline adapts to traffic changes; notification urgency scales with available time buffer |
| Proactive Context-Aware Systems | Week 5 | TEMPO's core purpose: anticipate user needs and act before the user asks |
| Wearables as Full Systems | Week 15 / Oura Ring | TEMPO aspires to the same pipeline: passive sensing → latent variable inference → proactive output |

---

## 7. Conclusion

TEMPO began as a frontend prototype with a clear purpose: eliminate the cognitive overhead of planning a morning. Over the course of this semester, the class has provided a theoretical vocabulary that explains precisely why such a system is worth building and what it would need to do it well.

Weiser's calm technology describes the goal: information that arrives at exactly the right time, from the periphery of attention, without demanding focus. Sweller's cognitive load theory describes the problem being solved: the morning routine is a genuine cognitive task that benefits from delegation to a system. Dey and Abowd's context dimensions describe what the system needs to know: time, location, activity, and individual preference. Davies and Gellersen's deployment failure research describes what will break it: untested assumptions about data quality and user behavior.

The favorite topic — accelerometers and step counting — represents not just an interesting piece of hardware, but the direct path from the current prototype to the future vision. A step counter is, at its core, a system that detects a human activity from raw sensor noise and produces a clean, useful output. That is exactly what TEMPO needs to do: detect waking, detect movement, detect departure, and adapt the morning timeline accordingly.

The prototype is incomplete. The backend is missing. The sensors are not yet integrated. But the design rationale is sound, the course has provided the intellectual framework to understand what "complete" would look like, and the seven screens that exist today are a working demonstration of the user experience that completion would produce.

### "The Morning TEMPO Saved Her"

*A short story illustrating the system in use.*

---

6:45 AM. Sofia's bedroom. It's still dark.

Her phone buzzes — not a harsh alarm, just a soft nudge from TEMPO.

*"Good morning, Sofia. Your 9:00 AM meeting at campus is in 2h 15min. There's a 23-minute traffic delay on your usual route. TEMPO has adjusted your wake-up time. Your morning timeline starts now."*

Her screen shows a vertical timeline:

- 6:45 — Wake up
- 6:55 — Shower (10 min)
- 7:05 — Coffee + check phone (15 min)
- 7:20 — Breakfast (20 min)
- 7:40 — Get dressed (15 min)
- 7:55 — Leave for campus
- 8:58 — Arrive (2 min buffer)

Sofia did not calculate any of this. She told TEMPO her routine once, in plain English: *"I usually shower for 10 minutes, spend about 15 minutes with coffee and checking my phone, eat breakfast for 20 minutes, and take about 15 minutes to get ready."* TEMPO parsed it, stored it, and used it.

7:10 AM. Kitchen.

Her phone lights up — no sound, just a gentle notification.

*"Traffic update: delay now 31 minutes. Consider leaving 8 minutes earlier. New departure: 7:47 AM."*

The timeline quietly shifts. Sofia takes one more sip and finishes her coffee a little faster. She is not stressed — the system is watching the road so she does not have to.

8:57 AM. Campus parking lot.

Sofia walks into her 9:00 AM meeting with 3 minutes to spare.

She did not think about traffic. She did not calculate her wake-up time. She did not mentally juggle commute time and routine duration and buffer windows at 6:45 in the morning.

She just followed a gentle timeline built for her, by her, before she was fully awake.

*That is TEMPO. That is ubiquitous computing. That is what we built — and what we are building toward.*

---

## 8. References

Dey, A. K., & Abowd, G. D. (1999). *Towards a better understanding of context and context-awareness*. In Proceedings of the Workshop on the What, Who, Where, When, and How of Context-Awareness (CHI 2000). Atlanta, GA.

Davies, N., & Gellersen, H. (2002). Beyond prototypes: Challenges and opportunities for context-aware computing. *IEEE Pervasive Computing*, 1(1), 9–12.

Sweller, J. (1988). Cognitive load during problem solving: Effects on learning. *Cognitive Science*, 12(2), 257–285.

Weiser, M. (1991). The computer for the 21st century. *Scientific American*, 265(3), 94–104.

Weiser, M., & Brown, J. S. (1996). Designing calm technology. *PowerGrid Journal*, 1(1).

---

## Appendix A: Application Screen Reference

| Screen | Route | Key Component File |
|--------|-------|--------------------|
| Login | `/` | `src/app/components/Login.tsx` |
| Welcome | `/welcome` | `src/app/components/WelcomeScreen.tsx` |
| Routine Setup | `/routine-setup` | `src/app/components/RoutineSetup.tsx` |
| Calendar Events | `/calendar` | `src/app/components/CalendarEvent.tsx` |
| Morning Timeline | `/timeline` | `src/app/components/MorningTimeline.tsx` |
| Traffic Notification | `/traffic-notification` | `src/app/components/TrafficNotification.tsx` |
| Morning Reminder | `/morning-reminder` | `src/app/components/MorningReminder.tsx` |

## Appendix B: Development Roadmap Summary

| Priority | Task | Estimated Effort |
|----------|------|-----------------|
| High | Supabase auth + database | 6–8 hours |
| High | Navigation state flow (RoutineContext) | 3–4 hours |
| High | Google Maps Traffic API | 4–5 hours |
| Medium | Google Calendar API integration | 8–10 hours |
| Medium | Web push notifications | 5–8 hours |
| Future | React Native migration | 12–16 hours |
| Future | Apple Watch / HealthKit integration | TBD |
| Future | Accelerometer-based wake detection | TBD |

*Total estimated backend completion (Tier 1 + 2): 26–35 hours*

---

*TEMPO — Day-to-Day Companion*
*CMSI Ubiquitous Computing — Milestone 4*
*May 2026*
