#!/usr/bin/env python3
"""
Generates Milestone 3 Written Report as both DOCX and PDF.
Day-to-Day Companion – CMSI 5998 UbiComp Design Project
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, HRFlowable, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER

OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'documents')
os.makedirs(OUT_DIR, exist_ok=True)

ICON_PATH = os.path.join(os.path.dirname(__file__), '..', 'resources', 'icon.png')
DEMO_DIR = os.path.join(os.path.dirname(__file__), '..', 'demo-video-png')

# Screenshots to include in Appendix B, with captions
SCREENSHOTS = [
    ("IMG_4663.PNG", "Figure 2. Morning timeline with traffic detected and schedule automatically adjusted."),
    ("IMG_4666.PNG", "Figure 3. Timeline showing clear roads — 9-minute commute to LMU, normal departure time."),
    ("IMG_4667.PNG", "Figure 4. \"Time to Leave\" native push notification delivered to the iPhone home screen."),
    ("IMG_4660.PNG", "Figure 5. Breakfast time notification on the lock screen alerting about traffic."),
]

# ─────────────────────────────────────────────
# REPORT CONTENT
# ─────────────────────────────────────────────

TITLE = "Day-to-Day Companion"
SUBTITLE = "Milestone 3 Written Report – Implementation and Testing"
COURSE = "CMSI 5998 – Ubiquitous Computing Design Project | Spring 2026"
AUTHOR = "Amanda Chaves"

SECTIONS = [
    {
        "heading": "1. Introduction",
        "body": [
            ("p", "Day-to-Day Companion is a context-aware ubiquitous computing system designed to reduce the mental effort of managing morning routines during time-sensitive transitions. The system uses real-world contextual data — including live traffic conditions, GPS location, and personal schedule preferences — to generate a backward-planned morning timeline and deliver timely, proactive notifications."),
            ("p", "Milestone 3 marks the transition from design to a fully functional native iOS application. Where Milestone 2 described the system's architecture and interaction model, this milestone delivers a working prototype installed and tested on a real device. The system now demonstrates all four core ubicomp properties: it senses context (GPS location, live traffic), infers what matters (commute time, departure window), adapts its behavior (timeline recalculation, notification rescheduling), and acts proactively (push and alarm-style alerts delivered to a locked phone)."),
            ("p", "This report documents the implementation decisions made during development, the testing scenarios used to evaluate the system, and the reflections and improvements that came out of real-world use."),
        ]
    },
    {
        "heading": "2. Core System Implementation",
        "body": [
            ("h2", "2.1 From Web Prototype to Native iOS App"),
            ("p", "The most significant implementation step in Milestone 3 was converting the React/TypeScript web prototype into a real native iOS application. This was done using Capacitor, a framework that wraps an existing web application in a native iOS shell without requiring a full rewrite."),
            ("p", "The migration involved three key changes. First, the Vite build configuration was updated to use relative asset paths, which is required when the app runs inside a native WebView rather than a browser. Second, a Capacitor configuration file was added to define the app's bundle identifier (edu.lmu.tempo) and native settings. Third, the iOS project was scaffolded and linked to the web build output, allowing the same React components to render natively inside an iOS application."),
            ("p", "The result is a standalone app that installs on a physical iPhone, appears on the home screen with its own icon, and runs completely independently from a browser or development server. The app's blue T/clock icon was programmatically generated using Python and embedded into all required iOS icon sizes."),

            ("h2", "2.2 Sensor Integration and Context Collection"),
            ("p", "The system integrates two active sensors in Milestone 3:"),
            ("bullet", "GPS Location (via @capacitor/geolocation): When the user sets up their routine, they can tap a 'Use GPS' button instead of manually entering their home address. The app calls the native geolocation API to get the device's current coordinates, then reverse-geocodes them to a human-readable address using the Mapbox Geocoding API. This removes a manual step from setup and grounds the system's commute calculations in the user's real physical location."),
            ("bullet", "Live Traffic Data (via Mapbox Directions API): The app calls the Mapbox driving-traffic profile to fetch the current commute duration from the user's address to LMU's campus. It simultaneously fetches a baseline no-traffic duration and computes the delay as the difference. This gives a real-time delay value (in minutes) that directly updates the timeline."),

            ("h2", "2.3 Context Inference and Adaptive Behavior"),
            ("p", "Context inference happens in the traffic service layer. The system classifies traffic into four levels based on the delay in minutes: none (0–2 min), light (3–8 min), moderate (9–20 min), and heavy (21+ min). This classification directly controls what the interface shows and what actions are triggered."),
            ("p", "When a delay of 3 or more minutes is detected, the system automatically:"),
            ("bullet", "Sets a 'quick-breakfast' adjustment flag in persistent storage"),
            ("bullet", "Recalculates the entire morning timeline using the actual delay value (not a hardcoded estimate)"),
            ("bullet", "Fires an immediate traffic alert notification if the app is in the background"),
            ("bullet", "Reschedules all future notifications to match the adjusted timeline"),
            ("p", "If traffic clears on a subsequent check, the adjustment flag is removed and the normal timeline is restored. This is a key improvement from earlier builds, where a stale traffic flag would persist even after roads cleared."),

            ("h2", "2.4 Persistent Profile and Returning User Flow"),
            ("p", "A major implementation addition in Milestone 3 is persistent profile storage. In previous milestones, all state was lost when the app was closed. Every reopening required the user to go through the full setup flow again — a significant usability problem for a daily-use system."),
            ("p", "In the current implementation, every piece of user state is written to localStorage when it changes, using a consistent key prefix (tempo_). This includes routine preferences (breakfast duration, get-ready time, morning routine description), the selected class and arrival buffer, the home address, notification preferences, and the user profile."),
            ("p", "When the app opens, state is loaded from storage before rendering. If a returning user has a saved profile and a saved class selection, the Welcome screen shows a personalized greeting — 'Welcome back, Amanda' — and a 'View My Morning' button that skips setup entirely and goes directly to the timeline. This is the cleanest demonstration of seamless interaction in the prototype."),

            ("h2", "2.5 Native Notifications"),
            ("p", "Notification delivery is implemented using @capacitor/local-notifications, which schedules native iOS push notifications from within the web layer. The system supports five notification types: wake-up, breakfast, start getting ready, leave home, and traffic alert."),
            ("p", "Each notification is scheduled using the computed timeline times. The 'leave home' notification, for example, is scheduled at the exact minute the user should depart based on their commute time, arrival buffer, and any active traffic delay. If the user taps 'Save & Schedule Alerts,' all future notifications are cancelled and rescheduled using the latest calculated times."),
            ("p", "The traffic alert is treated separately: it fires immediately (with a 2-second delay to feel like an incoming push) when traffic is first detected, regardless of the user's notification preferences for other events."),
            ("p", "One important limitation discovered during testing is that iOS local notifications respect the device's silent switch. If the phone is on silent, notifications appear on screen but play no sound. True alarm-style audio that overrides silent mode is restricted by Apple to the system Clock app. This was clearly documented in the user-facing settings panel."),

            ("h2", "2.6 Tools, Platforms, and Technologies"),
            ("p", "The following tools and frameworks were used in Milestone 3:"),
            ("table", [
                ["Technology", "Purpose"],
                ["React 18 + TypeScript 5", "UI components and application logic"],
                ["Vite 6", "Build tooling and asset bundling"],
                ["Tailwind CSS 4", "Styling and layout"],
                ["React Router 7", "Client-side navigation"],
                ["Capacitor 6 (iOS)", "Native iOS wrapper and device API bridge"],
                ["@capacitor/geolocation", "GPS location access on device"],
                ["@capacitor/local-notifications", "Scheduled native push notifications"],
                ["Mapbox Directions API", "Live traffic-aware commute time"],
                ["Mapbox Geocoding API", "Address lookup and GPS reverse geocoding"],
                ["Claude AI API (Anthropic)", "Natural language routine parsing"],
                ["localStorage", "Persistent user profile and preferences"],
                ["Python + Pillow", "App icon generation across all iOS sizes"],
            ]),
        ]
    },
    {
        "heading": "3. Implementation Challenges and Trade-offs",
        "body": [
            ("h2", "3.1 Node.js Version and Capacitor Compatibility"),
            ("p", "The development environment had Node.js v20 installed, but Capacitor 8 requires Node.js v22 or higher. The solution was to downgrade to Capacitor 6, which supports Node.js 18+. This introduced a secondary challenge: Capacitor 6's CapacitorCordova pod uses double-quoted framework header includes, which are rejected by Xcode with iOS 15+ deployment targets. The fix required adding a post-install hook to the Podfile that sets CLANG_ALLOW_NON_MODULAR_INCLUDES_IN_FRAMEWORK_MODULES to YES for all pod targets."),

            ("h2", "3.2 Hardcoded Traffic Delay Values"),
            ("p", "Early builds used hardcoded 15-minute and 20-minute values in the traffic adjustment variants. This caused a visible inconsistency: the live traffic banner might show a 4-minute delay while the timeline showed the user leaving 15 minutes earlier. The fix replaced all hardcoded offsets with the real trafficDelayMinutes value from Mapbox, with a 5-minute minimum floor to prevent adjustments too small to be meaningful."),

            ("h2", "3.3 Navigate During Render"),
            ("p", "After adding the persistent profile feature, the Login component called navigate() directly during render to skip to Welcome if a profile existed. This caused a blank white screen on app launch because React Router does not support navigation during the initial render cycle. The fix moved the navigation call into a useEffect hook that runs after mount, resolving the blank screen."),

            ("h2", "3.4 Sign in with Apple Capability"),
            ("p", "The original plan included real Sign in with Apple authentication using the @capacitor-community/apple-sign-in plugin. However, this feature requires the Sign in with Apple capability in Xcode, which is only available with a paid Apple Developer account ($99/year). Since the prototype uses a free personal team, the Sign in with Apple button uses a simulated login that saves a pre-filled profile (name and email) to localStorage. This is functionally equivalent for demonstration purposes — the profile persists across sessions and the app skips the login screen on return visits."),

            ("h2", "3.5 Notification Timing and App State"),
            ("p", "An important behavioral difference was discovered during testing: when the app is open in the foreground, iOS suppresses local notifications. They fire in the system but are not shown as banners and produce no sound. This means notifications only deliver correctly when the app is in the background or the phone is locked. This is expected iOS behavior and was accounted for in the testing methodology, but it is worth documenting as a real-world constraint."),
        ]
    },
    {
        "heading": "4. Testing Plan and Results",
        "body": [
            ("h2", "4.1 Testing Methodology"),
            ("p", "Testing was conducted as a combination of self-testing during development and a walkthrough test session using the installed iPhone app. The testing approach prioritized realistic use scenarios over isolated unit tests, consistent with the ubicomp focus on behavior in context."),
            ("p", "Three main scenarios were used:"),
            ("bullet", "Scenario A – First-time setup: Open the app cold, sign in, complete the routine setup, select a class, and verify the timeline generates correctly with the right wake-up, departure, and arrival times."),
            ("bullet", "Scenario B – Returning user: Close and reopen the app. Verify that the profile and settings persist, the Welcome screen shows the user's name, and 'View My Morning' loads the correct timeline without repeating setup."),
            ("bullet", "Scenario C – Traffic notification: With the app closed and phone locked, verify that the scheduled 'leave home' notification fires at the correct time and that the notification text reflects the real commute duration rather than a hardcoded value."),

            ("h2", "4.2 Testing Results"),
            ("p", "Scenario A passed consistently. The timeline correctly calculates backward from the class start time, applying the arrival buffer and real commute time. The GPS location button successfully detected the current location and filled in the address field without manual input. The AI routine parser correctly identified activities and their durations from a natural language description."),
            ("p", "Scenario B passed after fixing the navigate-during-render bug. The first attempt resulted in a blank white screen, which was diagnosed from the Xcode debug console. After moving the navigation call into useEffect, the returning user flow worked as expected. The user's name appeared in the greeting and 'View My Morning' loaded the timeline immediately."),
            ("p", "Scenario C revealed two findings. First, the initial notification was incorrectly labeled 'Quick breakfast — traffic today, leave earlier' even when traffic data showed a delay of only 2 minutes — below the 3-minute threshold used in the UI. This was because the notification service received the raw trafficDelayMinutes value (which can be a small positive number) rather than checking whether the threshold had been crossed. The fix aligned the notification payload with the same threshold used in the timeline. Second, the notification fired correctly when the phone was locked, but produced no sound when the app was open in the foreground. This is a known iOS behavior, not a bug."),

            ("h2", "4.3 User Feedback and Observed Behaviors"),
            ("p", "During self-testing, the following observations were made:"),
            ("bullet", "The leave time shown in the timeline was initially 15 minutes earlier than expected for a commute with only minor traffic. This was caused by the hardcoded traffic offset, which was corrected to use real delay values."),
            ("bullet", "The notification for breakfast said 'quick breakfast' in a no-traffic scenario. Users would find this confusing. Fixed by applying the same 3+ minute threshold before using traffic-aware notification text."),
            ("bullet", "The 'Use GPS' button in setup worked well and felt natural. Detecting location automatically removes a step that would otherwise require the user to type a precise address."),
            ("bullet", "The black 'Continue with Apple' button on the login screen looks like real Sign in with Apple, which is appropriate for the demo context. The profile persists correctly after sign-in."),
            ("bullet", "App icon appeared correctly on the iPhone home screen after the first Xcode build with the generated icon assets."),

            ("h2", "4.4 Key Performance Indicators"),
            ("table", [
                ["Feature", "Target", "Result"],
                ["GPS to address resolution", "< 3 seconds", "~1.5 seconds on device"],
                ["Mapbox traffic fetch", "< 5 seconds", "~2–3 seconds on WiFi"],
                ["Timeline computation", "Instant", "Instant (client-side)"],
                ["Returning user load time", "< 1 second", "~0.5 seconds"],
                ["Notification delivery (background)", "Within 30 seconds of scheduled time", "Delivered on time"],
                ["Profile persistence after restart", "Full state restored", "Confirmed working"],
            ]),
        ]
    },
    {
        "heading": "5. Evaluation and Reflection",
        "body": [
            ("h2", "5.1 How Well the System Meets Original Goals"),
            ("p", "The system was originally designed around one central goal from Milestone 1: reduce the cognitive burden of managing morning routines during time-sensitive transitions. The Milestone 3 prototype demonstrates this goal in a concrete way. The user sets up their routine once, and from that point forward the app handles the planning. It knows where they live, how long their commute is, and when their class starts. It wakes them up at the right time, reminds them to leave, and adjusts proactively if traffic changes."),
            ("p", "The fact that the system now runs as a native iPhone app — installed on the home screen, delivering real notifications to a locked phone — makes the ubicomp argument tangible. The computation is embedded in the user's daily environment rather than accessed deliberately."),
            ("p", "The persistent profile feature is the single most impactful addition in Milestone 3. A daily-use system that loses its settings every time the app is closed is not usable. With persistence, the app behaves as expected for a real product: set it up once, rely on it every day."),

            ("h2", "5.2 Refinements Made Based on Testing"),
            ("p", "Several specific refinements were made directly as a result of testing:"),
            ("bullet", "Traffic delay threshold alignment: The notification service now uses the same 3-minute threshold as the UI, preventing incorrect 'traffic detected' messages in low-delay conditions."),
            ("bullet", "Real delay values in timeline: All three traffic adjustment variants (quick breakfast, skip breakfast, coffee stop) now use the actual Mapbox delay value instead of hardcoded 15 or 20-minute offsets."),
            ("bullet", "Stale adjustment clearing: If traffic clears after an adjustment was previously triggered, the system now removes the adjustment and restores the normal timeline."),
            ("bullet", "Navigate during render fix: The Login screen's auto-redirect was moved into a useEffect to prevent blank screens on app launch."),

            ("h2", "5.3 Ethical, Technical, and Interaction Challenges"),
            ("p", "From an ethical standpoint, the system collects the user's home address and uses GPS to detect their location. These are sensitive data points. In the current prototype, this data is stored entirely on the device in localStorage and is never transmitted to any backend. The Mapbox API receives coordinates for routing purposes, but does not receive any personally identifying information. For a production system, a clear privacy policy and explicit user consent would be required before any location data is used."),
            ("p", "From a technical standpoint, the main challenge was the gap between what iOS allows web-based apps to do and what native apps can do. The silent switch limitation on notifications, the inability to add Sign in with Apple without a paid developer account, and the platform-specific Xcode configuration requirements all presented friction that a pure web prototype would not have encountered. Choosing Capacitor as the native wrapper was the right decision given the project scope, but it added meaningful setup complexity."),
            ("p", "From an interaction standpoint, the biggest tension is between automation and user control. The system makes decisions on the user's behalf — adjusting their breakfast duration, recalculating their wake-up time — without always asking for confirmation. This is the right choice for reducing cognitive load in the moment, but it risks surprising users who did not expect their schedule to change. A future version should make automatic adjustments more visible and easier to dismiss."),

            ("h2", "5.4 Failure Modes and Resilience"),
            ("p", "The following failure modes were considered and handled:"),
            ("bullet", "Traffic API failure: If the Mapbox request fails or times out, the timeline falls back to a default 60-minute commute estimate and shows an error banner explaining that live traffic is unavailable. The core timeline still displays and the user can still use the app."),
            ("bullet", "GPS failure or permission denied: If location access is denied or GPS fails, the GPS button shows a short error message ('Could not detect location. Enter manually.') and the address field remains editable. Setup can still be completed with a manually typed address."),
            ("bullet", "Notification permission denied: If the user denies notification permission, the timeline still displays correctly and serves as the primary guidance surface. The Alerts settings panel still shows preference options."),
            ("bullet", "App opened in foreground at notification time: Notifications are suppressed by iOS when the app is in the foreground. This is a platform behavior, not a system failure. The timeline on screen still shows the correct time information."),
        ]
    },
    {
        "heading": "6. Prototype Scope and Demonstrated Value",
        "body": [
            ("p", "The Milestone 3 prototype demonstrates the full core use case end to end. A user can:"),
            ("bullet", "Sign in and have their profile remembered across sessions"),
            ("bullet", "Tap 'Use GPS' to detect their home location automatically"),
            ("bullet", "Select their class from the Coursicle-based schedule"),
            ("bullet", "Describe their morning routine in natural language and have it parsed by AI"),
            ("bullet", "View a complete, traffic-adjusted morning timeline on their iPhone"),
            ("bullet", "Receive a notification on their locked phone telling them when to leave"),
            ("bullet", "Be alerted proactively if traffic changes before their departure"),
            ("p", "The system does not yet integrate real Apple Calendar data, does not support multiple daily commitments, and does not include a backend for multi-device sync. These are appropriate trade-offs for a Minimum Viable Prototype. The core value — a calm, smart morning planner that adapts to the real world — is fully demonstrated."),
        ]
    },
    {
        "heading": "7. Conclusion",
        "body": [
            ("p", "Day-to-Day Companion has moved from a web prototype to a fully functional native iOS app in Milestone 3. The system now demonstrates working sensing (GPS, traffic), context inference (commute calculation, delay classification), and adaptive behavior (timeline recalculation, notification rescheduling) on a real device in realistic conditions."),
            ("p", "Testing revealed several bugs and misalignments between intended and actual behavior — all of which were diagnosed, fixed, and documented. The refinements made as a result of testing made the system meaningfully more accurate and trustworthy."),
            ("p", "The project remains grounded in the design principles from Milestone 1: reduce cognitive load, support action rather than create decisions, and stay transparent about what the system is doing and why. As the system moves into Milestone 4, the focus will be on expanding notification reliability, exploring more robust authentication, and refining the user experience based on broader testing feedback."),
        ]
    },
    {
        "heading": "8. References",
        "body": [
            ("bullet", "Capacitor by Ionic. (2024). Capacitor Documentation. https://capacitorjs.com/docs"),
            ("bullet", "Mapbox. (2024). Directions API Documentation. https://docs.mapbox.com/api/navigation/directions/"),
            ("bullet", "Mapbox. (2024). Geocoding API Documentation. https://docs.mapbox.com/api/search/geocoding/"),
            ("bullet", "Anthropic. (2024). Claude API Documentation. https://docs.anthropic.com"),
            ("bullet", "Apple Developer Documentation. (2024). UNUserNotificationCenter. https://developer.apple.com/documentation/usernotifications"),
            ("bullet", "Weiser, M. (1991). The Computer for the 21st Century. Scientific American, 265(3), 94–104."),
            ("bullet", "React. (2024). React Documentation. https://react.dev"),
        ]
    },
]

# ─────────────────────────────────────────────
# DOCX GENERATION
# ─────────────────────────────────────────────

def generate_docx():
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.25)

    # Title
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title_para.add_run(TITLE)
    run.bold = True
    run.font.size = Pt(22)

    sub_para = doc.add_paragraph()
    run = sub_para.add_run(SUBTITLE)
    run.bold = True
    run.font.size = Pt(13)

    course_para = doc.add_paragraph()
    run = course_para.add_run(COURSE)
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    author_para = doc.add_paragraph()
    run = author_para.add_run(AUTHOR)
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    doc.add_paragraph()

    for section_data in SECTIONS:
        # Section heading
        h = doc.add_heading(section_data["heading"], level=1)
        h.style.font.size = Pt(14)

        for item in section_data["body"]:
            kind = item[0]
            content = item[1]

            if kind == "p":
                p = doc.add_paragraph(content)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.space_after = Pt(8)

            elif kind == "h2":
                h2 = doc.add_heading(content, level=2)
                h2.paragraph_format.space_before = Pt(10)

            elif kind == "bullet":
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(content)
                p.paragraph_format.space_after = Pt(4)

            elif kind == "table":
                rows = content
                table = doc.add_table(rows=len(rows), cols=len(rows[0]))
                table.style = 'Table Grid'
                for i, row_data in enumerate(rows):
                    row = table.rows[i]
                    for j, cell_text in enumerate(row_data):
                        cell = row.cells[j]
                        cell.text = cell_text
                        if i == 0:
                            for run in cell.paragraphs[0].runs:
                                run.bold = True
                doc.add_paragraph()

    # App icon image if it exists
    if os.path.exists(ICON_PATH):
        doc.add_heading("Appendix A – App Icon", level=1)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(ICON_PATH, width=Inches(1.5))
        cap = doc.add_paragraph("Figure 1. Tempo app icon as it appears on the iPhone home screen.")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(8)

    # App screenshots
    valid_screenshots = [(fn, cap) for fn, cap in SCREENSHOTS
                         if os.path.exists(os.path.join(DEMO_DIR, fn))]
    if valid_screenshots:
        doc.add_page_break()
        doc.add_heading("Appendix B – App Screenshots", level=1)
        intro = doc.add_paragraph(
            "The following screenshots were captured from the Tempo app running on a physical iPhone "
            "during real-world testing on April 27, 2026."
        )
        intro.paragraph_format.space_after = Pt(10)

        for filename, caption in valid_screenshots:
            img_path = os.path.join(DEMO_DIR, filename)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run()
            run.add_picture(img_path, width=Inches(2.2))
            cap_para = doc.add_paragraph(caption)
            cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap_para.paragraph_format.space_after = Pt(14)
            for run in cap_para.runs:
                run.font.size = Pt(9)
                run.font.italic = True

    out_path = os.path.join(OUT_DIR, "Milestone3_Written_Report.docx")
    doc.save(out_path)
    print(f"✓ DOCX saved: {out_path}")
    return out_path


# ─────────────────────────────────────────────
# PDF GENERATION
# ─────────────────────────────────────────────

def generate_pdf():
    out_path = os.path.join(OUT_DIR, "Milestone3_Written_Report.pdf")
    doc = SimpleDocTemplate(
        out_path,
        pagesize=letter,
        rightMargin=1.25*inch, leftMargin=1.25*inch,
        topMargin=1*inch, bottomMargin=1*inch,
    )

    styles = getSampleStyleSheet()

    style_title = ParagraphStyle('Title', parent=styles['Normal'],
        fontSize=22, fontName='Helvetica-Bold', spaceAfter=4, leading=26)
    style_subtitle = ParagraphStyle('Subtitle', parent=styles['Normal'],
        fontSize=13, fontName='Helvetica-Bold', spaceAfter=4, leading=16)
    style_meta = ParagraphStyle('Meta', parent=styles['Normal'],
        fontSize=10, fontName='Helvetica', textColor=colors.HexColor('#888888'), spaceAfter=4)
    style_h1 = ParagraphStyle('H1', parent=styles['Normal'],
        fontSize=14, fontName='Helvetica-Bold', spaceBefore=14, spaceAfter=6,
        textColor=colors.HexColor('#111111'), leading=18)
    style_h2 = ParagraphStyle('H2', parent=styles['Normal'],
        fontSize=11, fontName='Helvetica-Bold', spaceBefore=10, spaceAfter=4,
        textColor=colors.HexColor('#333333'), leading=15)
    style_body = ParagraphStyle('Body', parent=styles['Normal'],
        fontSize=10.5, fontName='Helvetica', leading=15, spaceAfter=8,
        alignment=TA_JUSTIFY)
    style_bullet = ParagraphStyle('Bullet', parent=styles['Normal'],
        fontSize=10.5, fontName='Helvetica', leading=14, spaceAfter=4,
        leftIndent=20, firstLineIndent=-12, alignment=TA_JUSTIFY)
    style_caption = ParagraphStyle('Caption', parent=styles['Normal'],
        fontSize=9, fontName='Helvetica-Oblique', alignment=TA_CENTER, spaceAfter=8)

    story = []

    # Header
    story.append(Paragraph(TITLE, style_title))
    story.append(Paragraph(SUBTITLE, style_subtitle))
    story.append(Paragraph(COURSE, style_meta))
    story.append(Paragraph(AUTHOR, style_meta))
    story.append(Spacer(1, 0.2*inch))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CCCCCC')))
    story.append(Spacer(1, 0.2*inch))

    for section_data in SECTIONS:
        story.append(Paragraph(section_data["heading"], style_h1))

        for item in section_data["body"]:
            kind = item[0]
            content = item[1]

            if kind == "p":
                story.append(Paragraph(content, style_body))

            elif kind == "h2":
                story.append(Paragraph(content, style_h2))

            elif kind == "bullet":
                story.append(Paragraph(f"• {content}", style_bullet))

            elif kind == "table":
                rows = content
                col_count = len(rows[0])
                available = 6.5 * inch
                col_width = available / col_count

                table_data = []
                for row in rows:
                    table_data.append([Paragraph(cell, ParagraphStyle('TC',
                        parent=styles['Normal'], fontSize=9, leading=12)) for cell in row])

                t = Table(table_data, colWidths=[col_width]*col_count)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F0F4F8')),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9F9F9')]),
                    ('TOPPADDING', (0, 0), (-1, -1), 5),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ]))
                story.append(t)
                story.append(Spacer(1, 0.1*inch))

    # App icon appendix
    story.append(PageBreak())
    story.append(Paragraph("Appendix A – App Icon", style_h1))
    story.append(Spacer(1, 0.1*inch))
    if os.path.exists(ICON_PATH):
        img = Image(ICON_PATH, width=1.5*inch, height=1.5*inch)
        img.hAlign = 'CENTER'
        story.append(img)
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph("Figure 1. Tempo app icon as it appears on the iPhone home screen.", style_caption))

    # App screenshots appendix — 2 per row
    valid_screenshots = [(fn, cap) for fn, cap in SCREENSHOTS
                         if os.path.exists(os.path.join(DEMO_DIR, fn))]
    if valid_screenshots:
        story.append(PageBreak())
        story.append(Paragraph("Appendix B – App Screenshots", style_h1))
        story.append(Paragraph(
            "The following screenshots were captured from the Tempo app running on a physical iPhone "
            "during real-world testing on April 27, 2026.",
            style_body
        ))
        story.append(Spacer(1, 0.15*inch))

        # iPhone screenshots are ~1179x2556 → ratio ~2.17 tall per unit wide
        IMG_W = 2.0 * inch
        IMG_H = IMG_W * (2556 / 1179)

        # Arrange in pairs
        pairs = [valid_screenshots[i:i+2] for i in range(0, len(valid_screenshots), 2)]
        for pair in pairs:
            row_imgs = []
            row_caps = []
            for filename, caption in pair:
                img_path = os.path.join(DEMO_DIR, filename)
                cell_img = Image(img_path, width=IMG_W, height=IMG_H)
                row_imgs.append(cell_img)
                row_caps.append(Paragraph(caption, style_caption))

            # Pad to 2 columns if odd
            while len(row_imgs) < 2:
                row_imgs.append(Spacer(1, 1))
                row_caps.append(Paragraph("", style_caption))

            img_table = Table(
                [row_imgs, row_caps],
                colWidths=[3.0*inch, 3.0*inch],
            )
            img_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, 0), 'BOTTOM'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ]))
            story.append(img_table)
            story.append(Spacer(1, 0.2*inch))

    doc.build(story)
    print(f"✓ PDF saved: {out_path}")
    return out_path


if __name__ == '__main__':
    generate_docx()
    generate_pdf()
    print("\n✅ Both files saved to documents/")
