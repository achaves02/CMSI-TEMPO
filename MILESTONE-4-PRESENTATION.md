# MILESTONE 4 PRESENTATION
## TEMPO - Day-to-Day Companion
### UbiComp Final Presentation

---

## PART 1: APP SUMMARY — WHAT WE BUILT

TEMPO is a mobile-first scheduling and routine management app prototype built in React/TypeScript. The core idea: instead of asking users to manually calculate when to wake up, TEMPO works **backwards from events to tell you when to set your alarm**.

### What's Working (Frontend Prototype — 7 Screens)

1. **Login/Signup** — OAuth UI (Google, Apple), email/password form
2. **Welcome Screen** — App intro and onboarding
3. **Routine Setup** — Natural language parsing of morning activities ("10 minutes to check my phone" → extracts 10 min)
4. **Calendar Events** — Event entry with time/location
5. **Morning Timeline** — Visual vertical timeline of the morning routine
6. **Traffic Notification** — Alert screen showing traffic delay warnings
7. **Morning Reminder** — Wake-up notification screen

### The Core Logic (What Makes It Unique)

**Backward-planned timeline algorithm:**

```
Wake-up time = Event time
            − commute time
            − getting-ready time (parsed from routine)
            − breakfast time
            − any other activities (parsed from natural language)
```

This is what the class taught us to call **proactive context-aware behavior**: the system anticipates what the user needs before they ask.

### What's Missing (Backend Layer)

| Missing | Why It Matters |
|---------|---------------|
| Real authentication | Users can't log in; data doesn't persist |
| Database | Routines reset on every visit |
| Google Calendar API | Events are entered manually |
| Traffic API (Google Maps) | Traffic data is fake/static |
| Push notifications | Reminders don't fire in background |
| Global state management | Data doesn't flow between screens |

---

## PART 2: FEASIBLE IMPROVEMENTS

### Tier 1 — High Impact, Low Effort (Do These First)

**1. Wire up Supabase authentication + database**
- All the UI screens already exist
- Supabase has drop-in Google/Apple OAuth
- Just needs: auth provider setup + store routines in PostgreSQL
- Estimated effort: ~6-8 hours

**2. Fix navigation state flow**
- Currently each screen is isolated; data doesn't carry forward
- React Context is already partially set up (RoutineContext.tsx exists)
- Need to connect it across all screens
- Estimated effort: ~3-4 hours

**3. Replace static traffic data with Google Maps API**
- The TrafficNotification screen already renders correctly
- Just needs real commute time calculation piped in
- Estimated effort: ~4-5 hours

### Tier 2 — Medium Effort, High Value

**4. Google Calendar API integration**
- Read events from user's real calendar
- Auto-populate CalendarEvent screen
- Requires Google OAuth scope + API key
- Estimated effort: ~8-10 hours

**5. Push notifications (web or native)**
- The MorningReminder screen exists — it just needs to fire
- Web: use the Notifications API + service workers
- Mobile: would require React Native migration
- Estimated effort: ~5-8 hours

### Tier 3 — Future Vision (If Migrating to Mobile)

**6. Apple Watch / HealthKit integration**
- Read sleep data to detect when user actually wakes up
- Use step data to confirm user is moving (started morning routine)
- Would require React Native + Expo + HealthKit bridge
- This is where class learnings about accelerometers become directly applicable

**7. Apple Watch wake-up detection via accelerometer**
- Instead of a fixed alarm, detect when user stops sleeping (low movement + accelerometer spike = waking up)
- Adapt the morning timeline in real-time based on actual wake time vs. planned wake time
- This connects HAR (Human Activity Recognition) directly to TEMPO's core feature

---

## PART 3: SEMESTER LEARNING SUMMARY

### Week 1-3 — What is UbiComp?

**Mark Weiser's vision (1991):** "The most profound technologies are those that disappear. They weave themselves into the fabric of everyday life until they are indistinguishable from it."

Three scales of devices:
- **Tabs** — small, worn (smartwatch, phone)
- **Pads** — medium (tablet)
- **Boards** — large (smart displays, walls)

**Calm Technology (Weiser & Brown, 1996):**
Technology should move between center and periphery of our attention. A good notification doesn't demand focus — it informs from the edge. TEMPO's morning reminder is designed exactly this way: it tells you what you need to know before you need to know it.

**Cognitive Load Theory (Sweller, 1988):**
Human working memory is limited. Apps that require users to manually calculate wake-up times, check traffic, and manage their morning routine all at once create cognitive overload. TEMPO offloads that calculation to the system.

---

### Week 4 — UbiComp at the Super Bowl + Sensors → Context

**Wearables in sports:**
- Riddell Axiom helmet uses accelerometers and gyroscopes to detect head impact
- Sensor data → infer context (was this a dangerous hit?)
- Same principle applies to fitness wearables tracking steps, calories, activity

**UCPM — User Context Perception Model:**
There is always a **gap** between what sensors measure and what humans perceive. A system that detects "high motion" doesn't know if you're running to a meeting or exercising. Context inference requires combining multiple signals.

Key principle: *Sensors don't answer "why?" — they answer "what happened?"*

---

### Week 5 — Context-Aware Computing

**5 Dimensions of Context (Dey & Abowd):**
1. **Time** — what time is it?
2. **Location** — where are you?
3. **Activity** — what are you doing?
4. **Individuality** — who are you?
5. **Relations** — who/what is around you?

TEMPO uses: time, location (traffic), activity (morning routine phase), individuality (your specific routine preferences).

**Peer Projects seen in class:**
- GEMME earring — health tracking wearable using physiological sensors
- Workout Tracker — Apple Watch IMU (accelerometer + gyroscope) for rep counting
- Smart Bus Window — GPS + light sensors for transit AR

---

### Week 6 — Implicit Interaction

**From Explicit to Implicit:**
Explicit = user deliberately types or taps a command.
Implicit = system infers intent from behavior, sensors, context — *"actions not primarily aimed at interacting with a computerized system but nevertheless captured and interpreted by it."*

TEMPO's current design is mostly **explicit** (user types their routine). The future vision is **implicit**: the system learns your routine from behavior, detects when you're awake via accelerometer, and adapts the timeline automatically.

**Context as Data:**
Every interaction creates valuable contextual information. The challenge: this enriches services but requires careful privacy consideration.

**Key risks of context-awareness:**
- Potential for overreach / becoming invasive
- Loss of user control
- Storing sensitive behavioral data

---

### Week 8 — Sensors Deep Dive

**What is a Sensor?**
A device that receives a **stimulus** (physical quantity) and responds with an **electrical signal** that can be amplified and processed.

**Classification:**
- Contact vs. Noncontact (touchscreen vs. motion sensor)
- Passive vs. Active (photocell vs. ultrasonic)
- Absolute vs. Relative (thermometer vs. accelerometer)

**Accelerometers:**
- **Definition:** measures force applied to a mass (F=ma)
- **Type studied:** Capacitive MEMS (Micro-Electro-Mechanical System)
- **How it works:**
  - A tiny mass is suspended between fixed plates
  - Force causes the mass to move
  - Movement changes the distance between capacitor plates
  - Capacitance change → voltage variation proportional to acceleration
  - Measured in 3 axes: X, Y, Z
- **Applications:** screen rotation, step counting, fall detection, activity recognition

**Gyroscopes:**
- **Definition:** measures angular momentum due to rotation
- **How it works:** Based on Coriolis effect — tuning fork oscillators vibrate; rotation changes the vibration pattern
- **Electrical signal:** voltage proportional to angular velocity, measured on 3 axes
- **Applications:** image stabilization, navigation, gaming, VR/AR

**Modern smartphones contain:** accelerometer, gyroscope, magnetometer, proximity sensor, ambient light, GPS, microphone, camera, barometer, fingerprint sensor.

---

### Week 9 — Sensor Data: From Acquisition to Activity

**Key principle:** Sensors generate enormous amounts of raw data. The challenge is turning raw numbers into meaningful human context.

**Sensor limitations:**
- They don't answer "why?" — only "what happened?"
- Data has quality issues: noise, intrusion, comfort constraints
- Sensors can generate far more data than is useful

**The step-by-step approach to context detection:**
1. Identify key parameters (what characterizes this context?)
2. Select appropriate sensors
3. Ensure data accuracy and consistency
4. Account for variability and edge cases
5. Optimize for real-time, energy-efficient processing

---

### THE FAVORITE TOPIC: How Wearables Count Steps

#### The Accelerometer Signal During Walking

When you walk, each footstrike creates a **characteristic acceleration spike** — your body bobs up and down with each step, and the accelerometer captures this as a periodic wave.

**What the raw data looks like:**
- At rest: near-constant values (just gravity ~9.8 m/s² on the Z axis)
- Walking: rhythmic oscillations with peaks corresponding to footstrikes
- Running: higher amplitude, higher frequency peaks
- Driving: low, irregular oscillations

#### The Step Counting Algorithm

1. **Collect data** — Sample accelerometer at ~50-100Hz (50-100 readings per second)
2. **Compute signal magnitude** — Combine X, Y, Z into one number: `SMA = sqrt(x² + y² + z²)` — this removes orientation dependency (it doesn't matter how you hold your phone)
3. **Filter noise** — Apply a low-pass filter to remove high-frequency vibration (not from steps) and keep the 1-3Hz walking signal
4. **Set threshold** — Find a value above the baseline noise level
5. **Detect peaks** — Each peak above the threshold = one step
   - Rule: peaks must be at least ~300ms apart (you can't physically step faster than ~3 steps/second)
   - Count peaks = count steps

#### Why Placement Matters

| Device Location | Challenge |
|----------------|-----------|
| Pocket | Phone orientation varies; must use magnitude, not single axis |
| Wrist (Apple Watch) | Arm swing, not just footstrike; needs more sophisticated model |
| Ankle | Most direct signal; used in medical research |
| Chest | Good for breath + heart rate correlation |

#### How Apple Watch Does It Better

Apple Watch uses **sensor fusion** — combining accelerometer + gyroscope + barometer:
- Accelerometer detects step rhythm
- Gyroscope detects arm swing pattern (confirms walking vs. phone tapping)
- Barometer detects elevation change (differentiates stairs from flat walking)
- ML model trained on millions of users corrects for individual gait differences

This is the **Activity Recognition Chain (ARC)** in action:
1. **Signal acquisition** — raw sensor readings
2. **Pre-processing** — noise filtering, normalization
3. **Segmentation** — breaking signal into windows (e.g., 2-second windows)
4. **Feature extraction** — mean, variance, frequency components
5. **Classification** — is this walking, running, or stairs?

#### The HAR Challenge

**Why raw data isn't enough:**
- A single (x,y,z) reading at one moment has no context
- You need patterns over time
- The same motion looks different depending on where the device is worn

**Types of features extracted from accelerometer data:**
- **Time domain:** mean, standard deviation, min/max of signal
- **Frequency domain:** dominant frequency (1-3Hz for walking), energy in frequency bands
- **Correlation-based:** how X, Y, Z axes relate to each other (changes during different activities)

**The Feature Explosion Problem:**
With 3 axes, multiple sensors, multiple feature types → easily 100+ possible features. Machine learning (Random Forest, SVM, Neural Networks) selects what actually matters. Top features typically: standard deviation of signal, frequency domain energy, signal magnitude area.

**False positives/negatives:**
- Car vibration can look like steps → must filter by frequency and rhythm
- Phone in a bag being jostled ≠ walking
- Apple uses "pedestrian dead reckoning" — combining GPS + step count for more accurate positioning

---

### Week 10-11 — Human Activity Recognition (HAR)

**ARC — Activity Recognition Chain** goals:
1. Reduce variability and noise
2. Increase signal quality
3. Achieve generalizability (works for different people, locations, devices)

**Activities in typical HAR datasets:**
- Walking (sidewalk, treadmill, mixed surface)
- Stairs (up and down)
- Jogging
- Sitting, standing, lying

**The key insight:** the same person walking on a treadmill vs. outside produces slightly different signals. Generalizability is hard — systems trained in labs break in deployment.

---

### Week 12 — Wearables: Historical Perspective

**Wearable definition:** Electronic devices worn on the body that augment perception, enhance physical capabilities, or mediate interaction.

**History:** Thorp and Shannon (early 1960s) — first wearable computer: a cigarette-pack-sized device worn in a shoe to predict roulette wheel outcomes. The first "wearable" was built for cheating at casinos.

**Modern wearables as full UbiComp systems (Oura Ring, Week 15):**
- **PPG sensor** — photoplethysmography measures blood volume changes (heart rate, HRV)
- **3-axis accelerometer** — activity recognition, sleep/wake classification, motion artifact detection
- **NTC temperature sensors** — dual sensors for gradient estimation (body temp changes)
- Combines all sensors → infers **latent variables**: sleep stage, recovery score, stress level
- This is the complete UbiComp pipeline: sense → process → infer → present

---

### Week 13 (Async) — Real-World Deployment Failures

**Davies & Gellersen key insight:**
Context-sensing systems work in the lab and break in deployment. The gap between a controlled prototype and a robust deployed system is enormous. You train on a finite sample of an infinitely variable world.

**Applied to TEMPO directly:**
> "A system like ours — which infers what a user needs in the morning based on calendar events, traffic conditions, and routine preferences — could easily break down in deployment. The system assumes it has accurate, real-time data: that the calendar is up to date, that traffic estimates are reliable, and that the user actually follows their stated routine. In practice, a last-minute meeting change might not sync in time, or a user running late might have already left before the reminder fires."

This is exactly why **confidence scores** and **manual override** are critical in TEMPO's future design.

---

### Week 14 — User Interface in UbiComp

**UbiComp interfaces go beyond screens:**
- Can be embedded in environment, objects, or body
- New paradigms: natural input via touch/thermal, seamless perceptual computing via wearables, eco-conscious materials as passive interactive surfaces

**Case studies:**
- **UbiTouch** — thermal imaging touch detection (~60ms latency); works on any surface
- **Heads-Up Computing** — AR glasses + ring mouse; based on multitasking theory (ACT-R); adaptive to perceptual load

**Context-aware UI risks:**
- Users memorize menu locations — dynamic interfaces break mental models
- If features disappear based on context, users never learn they exist ("Adaptive menus killed")
- Clarity is essential: if the reasoning behind adaptations isn't clear, users lose trust

---

### Week 15 — The Future is Embedded

**Oura Ring as a complete UbiComp system:**
Inputs noisy physiological + motion signals → outputs latent variables (sleep stage, recovery, stress) → this is **time-series inference under uncertainty**

The ring does what TEMPO's future vision aspires to do: passively monitor context and proactively surface relevant information at the right moment.

---

## PART 4: HOW CLASS LEARNINGS CONNECT TO TEMPO

| Class Concept | How It Shows Up in TEMPO |
|--------------|-------------------------|
| Calm Technology | Morning reminders arrive before you need to act; TEMPO fades to background after setup |
| Cognitive Load Theory | Offloads wake-time calculation to the system; user just enters their event |
| 5 Dimensions of Context | TEMPO uses time + location (traffic) + activity (morning phase) + individuality (your routine) |
| Implicit Interaction | Future: accelerometer detects you're awake; routine adapts automatically |
| Sensor Fusion | Future: Apple Watch accelerometer + GPS + calendar data → smarter predictions |
| HAR / Step Counting | Future: detect commute mode (walking vs. driving) to adjust timeline |
| Real-World Deployment Failures | TEMPO assumes perfect data; needs confidence scoring and graceful degradation |
| Context-Adaptive UI | Morning timeline adapts to traffic conditions; notifications adjust based on urgency |
| UCPM Gap | TEMPO's current gap: it can't tell if you actually woke up at the planned time |
| Proactive Applications | TEMPO's core purpose: anticipates your needs and acts before you ask |

---

## PART 5: SHORT STORY — A DAY WITH TEMPO

### "The Morning TEMPO Saved Her"

---

**6:45 AM. Sofia's bedroom. It's still dark.**

Her phone buzzes — not a harsh alarm, just a soft nudge from TEMPO.

*"Good morning, Sofia. Your 9:00 AM meeting at campus is in 2h 15min. There's a 23-minute traffic delay on your usual route. TEMPO has adjusted your wake-up time. Your morning timeline starts now."*

[SCREEN: Morning Timeline — a vertical timeline appears]
- 6:45 — Wake up
- 6:55 — Shower (10 min)
- 7:05 — Coffee + check phone (15 min)
- 7:20 — Breakfast (20 min)
- 7:40 — Get dressed (15 min)
- 7:55 — Leave for campus
- 8:58 — Arrive (2 min buffer)

Sofia didn't calculate any of this. She told TEMPO her routine once, in plain language:
> "I usually shower for 10 minutes, spend about 15 minutes with coffee and checking my phone, eat breakfast for 20 minutes, and take about 15 minutes to get ready."

TEMPO parsed it. TEMPO remembered it. TEMPO did the math.

---

**7:10 AM. Kitchen.**

Sofia is mid-coffee when her phone lights up — no sound, just a gentle glow.

*"Traffic update: delay now 31 minutes. Consider leaving 8 minutes earlier. New departure: 7:47 AM."*

[SCREEN: Traffic Notification — a subtle banner at the top of her timeline shifts]

Sofia nods, takes one more sip, and finishes her coffee a little faster. She doesn't stress — the system is watching the road so she doesn't have to.

---

**FUTURE FEATURE (Not Yet Built):**

*What TEMPO will do when we add Apple Watch integration:*

Sofia's Apple Watch detects she hasn't moved yet at 6:47 AM — her accelerometer shows the low-variance, flat signal of someone still lying in bed. TEMPO gently escalates: a second nudge, slightly stronger.

At 6:52 AM, the accelerometer registers a sudden spike — she sat up. TEMPO registers this as "user is awake" and starts the timeline countdown from that moment, not from the scheduled time.

By the time Sofia reaches the kitchen, TEMPO has already quietly recalculated: she started 7 minutes late, so it shaves 3 minutes from the coffee window and 4 minutes from breakfast, and tells her — calmly — *"You're on track. Small adjustment made."*

No alarm blaring. No cognitive math at 7 AM. Just a calm system doing its job in the background.

---

**ANOTHER FUTURE FEATURE (Not Yet Built):**

*What TEMPO will do when it learns your patterns:*

After 2 weeks of data, TEMPO notices: Sofia always takes 18 minutes in the shower on Mondays (she washes her hair), but only 10 minutes Tuesday through Friday. It adjusts the Monday timeline automatically, without her having to update anything.

It also notices she consistently leaves 5 minutes later than planned. So it starts factoring in a "Sofia delay" buffer — a small, personal calibration that makes its predictions more accurate over time.

This is **implicit interaction**: the system learns from behavior and adapts without being asked.

---

**8:57 AM. Campus parking lot.**

Sofia walks into her 9:00 AM meeting with 3 minutes to spare.

She didn't think about traffic. She didn't calculate when to wake up. She didn't mentally juggle commute time and routine steps.

She just followed a gentle timeline that was built for her, by her, before she was even fully awake.

**That's TEMPO. That's ubiquitous computing. That's what we built — and what we're building toward.**

---

## PRESENTATION STRUCTURE (Suggested Order)

1. **Open with the story** — read or describe "The Morning TEMPO Saved Her" (2 min)
2. **Show the app** — walk through all 7 screens; demo the AI parsing ("say something like '10 minutes to check my phone' and watch what it extracts") (3 min)
3. **What's missing + feasible next steps** — be honest about the backend gap; show the roadmap (2 min)
4. **Semester learnings** — hit the highlights: UbiComp definition, calm tech, context dimensions, sensors, HAR, deployment failures (5 min)
5. **The favorite topic: Accelerometers** — explain step counting with the algorithm; connect to Apple Watch (3 min)
6. **How it all connects** — show the table mapping class concepts to TEMPO features (2 min)
7. **Close with vision** — future TEMPO with Apple Watch, HAR, implicit interaction (1 min)

---

*Prepared for CMSI UbiComp — Milestone 4 Presentation*
*May 2026*
