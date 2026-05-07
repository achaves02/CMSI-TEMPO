#!/usr/bin/env python3
"""Generates the Milestone 3 Slide Plan PDF."""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER

OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'documents')
os.makedirs(OUT_DIR, exist_ok=True)

ACCENT   = colors.HexColor('#0284C7')
LIGHT_BG = colors.HexColor('#F0F8FF')
MID_BG   = colors.HexColor('#E0F2FE')
RULE     = colors.HexColor('#BAE6FD')
DARK     = colors.HexColor('#0F172A')
MUTED    = colors.HexColor('#475569')
WHITE    = colors.white

def build_pdf():
    out_path = os.path.join(OUT_DIR, 'Milestone3_Slide_Plan.pdf')
    doc = SimpleDocTemplate(
        out_path, pagesize=letter,
        leftMargin=1*inch, rightMargin=1*inch,
        topMargin=0.9*inch, bottomMargin=0.9*inch,
    )

    styles = getSampleStyleSheet()

    s_doc_title = ParagraphStyle('DocTitle',
        fontSize=20, fontName='Helvetica-Bold',
        textColor=ACCENT, spaceAfter=2, leading=24)
    s_doc_sub = ParagraphStyle('DocSub',
        fontSize=11, fontName='Helvetica',
        textColor=MUTED, spaceAfter=16)
    s_slide_label = ParagraphStyle('SlideLabel',
        fontSize=8, fontName='Helvetica-Bold',
        textColor=WHITE, leading=10)
    s_slide_title = ParagraphStyle('SlideTitle',
        fontSize=13, fontName='Helvetica-Bold',
        textColor=DARK, spaceBefore=0, spaceAfter=4, leading=16)
    s_note = ParagraphStyle('Note',
        fontSize=9, fontName='Helvetica-Oblique',
        textColor=MUTED, spaceAfter=6, leading=12)
    s_body = ParagraphStyle('Body',
        fontSize=9.5, fontName='Helvetica',
        textColor=DARK, spaceAfter=3, leading=13)
    s_bullet = ParagraphStyle('Bullet',
        fontSize=9.5, fontName='Helvetica',
        textColor=DARK, spaceAfter=3, leading=13,
        leftIndent=14, firstLineIndent=-10)
    s_sub_bullet = ParagraphStyle('SubBullet',
        fontSize=9, fontName='Helvetica',
        textColor=MUTED, spaceAfter=2, leading=12,
        leftIndent=28, firstLineIndent=-10)
    s_section = ParagraphStyle('Section',
        fontSize=10, fontName='Helvetica-Bold',
        textColor=ACCENT, spaceAfter=4, spaceBefore=6)
    s_summary_h = ParagraphStyle('SumH',
        fontSize=12, fontName='Helvetica-Bold',
        textColor=DARK, spaceBefore=10, spaceAfter=6)
    s_caption = ParagraphStyle('Caption',
        fontSize=8.5, fontName='Helvetica-Oblique',
        textColor=MUTED, alignment=TA_CENTER, spaceAfter=4)

    def slide_header(num, title, note=None, keep=False, new=False):
        """Returns a table that acts as a coloured slide header."""
        badge_text = 'KEEP & UPDATE' if keep else ('NEW' if new else '')
        badge_color = colors.HexColor('#0369A1') if keep else (
            colors.HexColor('#059669') if new else ACCENT)

        label_text = f'SLIDE {num}'
        header_data = [[
            Paragraph(label_text, s_slide_label),
            Paragraph(badge_text,  ParagraphStyle('Badge',
                fontSize=8, fontName='Helvetica-Bold',
                textColor=WHITE, alignment=1)),
        ]]
        header_table = Table(header_data, colWidths=[0.8*inch, 5.6*inch])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), badge_color),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (0, 0), 8),
            ('RIGHTPADDING', (1, 0), (1, 0), 8),
            ('ROUNDEDCORNERS', [4, 4, 0, 0]),
        ]))
        elems = [header_table, Paragraph(title, s_slide_title)]
        if note:
            elems.append(Paragraph(f'Note: {note}', s_note))
        return elems

    def mini_table(rows, col_widths=None):
        if col_widths is None:
            w = 6.5 * inch / len(rows[0])
            col_widths = [w] * len(rows[0])
        tdata = [[Paragraph(c, ParagraphStyle('TC',
            fontSize=8.5, fontName='Helvetica', leading=11)) for c in r]
            for r in rows]
        t = Table(tdata, colWidths=col_widths)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), MID_BG),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8.5),
            ('GRID', (0, 0), (-1, -1), 0.4, RULE),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT_BG]),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        return t

    def spacer(h=0.1):
        return Spacer(1, h * inch)

    def rule():
        return HRFlowable(width='100%', thickness=0.5,
                          color=RULE, spaceAfter=8, spaceBefore=4)

    story = []

    # ── Document Title ─────────────────────────────────────────────
    story.append(Paragraph('TEMPO — Milestone 3', s_doc_title))
    story.append(Paragraph(
        'Presentation Slide Plan  |  CMSI 5998 UbiComp Design Project  |  Amanda Chaves',
        s_doc_sub))
    story.append(HRFlowable(width='100%', thickness=2, color=ACCENT,
                             spaceAfter=6, spaceBefore=0))
    story.append(Paragraph(
        '13 slides  •  ~20–25 minutes of content + Q&A  •  '
        'Use the Milestone 2 blue gradient Canva template throughout.',
        s_note))
    story.append(spacer(0.15))

    # ── Slide 1 ─────────────────────────────────────────────────────
    story += slide_header(1, 'Title Slide', keep=True)
    story.append(Paragraph('<b>Left (blue side):</b>', s_section))
    story.append(Paragraph('• TEMPO', s_bullet))
    story.append(Paragraph('• Day-to-Day Routine Companion', s_bullet))
    story.append(Paragraph('<b>Right / below:</b>', s_section))
    story.append(Paragraph('• Milestone 3: Implementation &amp; Testing', s_bullet))
    story.append(Paragraph('• Amanda Chaves — CMSI 5998, Spring 2026', s_bullet))
    story.append(rule())

    # ── Slide 2 ─────────────────────────────────────────────────────
    story += slide_header(2, 'Quick Recap — Problem & Goal',
        note='30-second anchor. Do not dwell on this.', keep=True)
    story.append(Paragraph('<b>Left (blue side):</b> "Problem &amp; Goal"', s_section))
    story.append(Paragraph(
        '• People manage time, traffic, and tasks manually every morning '
        '→ cognitive load', s_bullet))
    story.append(Paragraph(
        '• Goal: a calm, context-aware planner that adapts to the real world', s_bullet))
    story.append(Paragraph(
        '• Milestone 3: What was actually built, tested, and learned', s_bullet))
    story.append(rule())

    # ── Slide 3 ─────────────────────────────────────────────────────
    story += slide_header(3, 'From Web Prototype to Native iPhone App', new=True)
    story.append(Paragraph('<b>Left (blue side):</b> "What changed in M3"', s_section))
    story.append(Paragraph('• M2: React web app running in a browser', s_bullet))
    story.append(Paragraph('• M3: Fully installed native iOS app on a real iPhone', s_bullet))
    story.append(Paragraph('• Built using Capacitor 6 — wraps the web app in a native shell', s_bullet))
    story.append(Paragraph('• Custom app icon generated programmatically (Python + Pillow)', s_bullet))
    story.append(Paragraph('• Runs independently — no USB cable or dev server needed', s_bullet))
    story.append(Paragraph(
        '<b>Visual:</b> IMG_4667.PNG in the corner (shows Tempo icon on real iPhone home screen)',
        s_note))
    story.append(rule())

    # ── Slide 4 ─────────────────────────────────────────────────────
    story += slide_header(4, 'What Was Built — Core Features', new=True)
    story.append(Paragraph('<b>Left (blue side):</b> "Core Features Implemented"', s_section))
    story.append(mini_table([
        ['Feature', 'How'],
        ['Sign In + Persistent Profile', 'Simulated Apple login, localStorage'],
        ['GPS Auto-detect Location', '@capacitor/geolocation + Mapbox reverse geocoding'],
        ['Live Traffic', 'Mapbox Directions API — real-time delay in minutes'],
        ['AI Routine Parsing', 'Claude API — natural language → activity list'],
        ['Native Push Notifications', '@capacitor/local-notifications — fires to locked phone'],
    ], col_widths=[2.5*inch, 4.0*inch]))
    story.append(rule())

    # ── Slide 5 ─────────────────────────────────────────────────────
    story += slide_header(5, 'Sense → Infer → Act (Updated)', keep=True,
        note='Keep the same diagram layout from M2. Update the text to show what is NOW implemented.')
    story.append(Paragraph('<b>Sense (now real data):</b>', s_section))
    story.append(Paragraph('• GPS coordinates from device', s_bullet))
    story.append(Paragraph('• Live traffic delay from Mapbox (minutes above baseline)', s_bullet))
    story.append(Paragraph('<b>Infer:</b>', s_section))
    story.append(Paragraph(
        '• Traffic classification: none / light / moderate / heavy (3-min threshold)', s_bullet))
    story.append(Paragraph('• Backward timeline calculation from class start time', s_bullet))
    story.append(Paragraph('<b>Act:</b>', s_section))
    story.append(Paragraph('• Recalculate wake-up, breakfast, and leave times', s_bullet))
    story.append(Paragraph(
        '• Fire native push notifications: wake-up, breakfast, leave home, traffic alert', s_bullet))
    story.append(rule())

    # ── Slide 6 ─────────────────────────────────────────────────────
    story += slide_header(6, 'Live Demo', new=True,
        note='Full-screen blue slide. Play screen recording(s) directly in Canva or embed as video.')
    story.append(Paragraph('<b>Recommended recordings:</b>', s_section))
    story.append(Paragraph(
        '• ScreenRecording_04-27-2026 11-50-28_1.MP4 — shows timeline + traffic alert notification',
        s_bullet))
    story.append(Paragraph(
        '• ScreenRecording_04-27-2026 12-20-14_1.MP4 — shows "Time to Leave" notification on home screen',
        s_bullet))
    story.append(Paragraph('<b>Walk-through script:</b>', s_section))
    story.append(Paragraph('1. Open app → arriving user sees "Welcome back"', s_bullet))
    story.append(Paragraph('2. View morning timeline — commute time shown from GPS', s_bullet))
    story.append(Paragraph('3. Traffic detected → schedule adjusts automatically', s_bullet))
    story.append(Paragraph('4. Phone locked → "Time to Leave" notification fires on screen', s_bullet))
    story.append(rule())

    # ── Slide 7 ─────────────────────────────────────────────────────
    story += slide_header(7, 'App Screenshots — The App in Action', new=True,
        note='Clean white or light blue background. Arrange 4 screenshots in a 2x2 grid.')
    story.append(mini_table([
        ['File', 'Caption'],
        ['IMG_4663.PNG', 'Morning timeline — traffic detected, schedule adjusted automatically'],
        ['IMG_4666.PNG', 'Clear roads — 9-min commute, normal departure time restored'],
        ['IMG_4667.PNG', '"Time to Leave" native notification on iPhone home screen'],
        ['IMG_4660.PNG', 'Lock screen — Breakfast Time notification with traffic alert'],
    ], col_widths=[2.2*inch, 4.3*inch]))
    story.append(rule())

    # ── Slide 8 ─────────────────────────────────────────────────────
    story += slide_header(8, 'Testing Methodology', new=True)
    story.append(Paragraph('<b>Left (blue side):</b> "How I Tested"', s_section))
    story.append(Paragraph('• Self-testing on a physical iPhone in real-world conditions', s_bullet))
    story.append(Paragraph('• Three scenarios:', s_bullet))
    story.append(Paragraph(
        '◦  Scenario A — First-time setup: sign in, enter routine, generate timeline', s_sub_bullet))
    story.append(Paragraph(
        '◦  Scenario B — Returning user: close and reopen app, verify profile + timeline persist',
        s_sub_bullet))
    story.append(Paragraph(
        '◦  Scenario C — Notification on locked phone: verify alert fires at correct time with correct message',
        s_sub_bullet))
    story.append(spacer(0.05))
    story.append(Paragraph('<b>KPIs (small table on slide):</b>', s_section))
    story.append(mini_table([
        ['Metric', 'Target', 'Result'],
        ['GPS → address resolution', '< 3 sec', '~1.5 sec'],
        ['Traffic fetch (Mapbox)', '< 5 sec', '~2–3 sec on WiFi'],
        ['Notification delivery (locked)', 'Within 30 sec', 'On time'],
        ['Profile after app restart', 'Full state restored', 'Confirmed'],
    ], col_widths=[2.8*inch, 1.7*inch, 2.0*inch]))
    story.append(rule())

    # ── Slide 9 ─────────────────────────────────────────────────────
    story += slide_header(9, 'Testing Results — What We Found & Fixed', new=True)
    story.append(Paragraph('<b>Left (blue side):</b> "Bugs Found → Fixed"', s_section))
    story.append(Paragraph('<b>What passed:</b>', s_section))
    story.append(Paragraph('• Timeline calculates correctly backward from class start time', s_bullet))
    story.append(Paragraph('• GPS detects location and fills address field automatically', s_bullet))
    story.append(Paragraph('• Returning user sees "Welcome back" and skips setup', s_bullet))
    story.append(Paragraph('• Notification fires on locked phone', s_bullet))
    story.append(Paragraph('<b>Bugs found and fixed:</b>', s_section))
    story.append(Paragraph(
        '• "Quick breakfast — traffic today" fired with only 2-min delay '
        '→ fixed: aligned notification with 3-min threshold', s_bullet))
    story.append(Paragraph(
        '• Leave time was 15 min too early '
        '→ fixed: replaced hardcoded offset with real Mapbox delay value', s_bullet))
    story.append(Paragraph(
        '• Blank white screen on app launch '
        '→ fixed: moved navigation call from render into useEffect', s_bullet))
    story.append(Paragraph(
        '<b>Visual:</b> IMG_4660.PNG as a small call-out (the notification that was initially mislabeled)',
        s_note))
    story.append(rule())

    # ── Slide 10 ────────────────────────────────────────────────────
    story += slide_header(10, 'Ubicomp Evaluation — Does It Feel Like Ubicomp?', new=True)
    story.append(Paragraph('<b>Left (blue side):</b> "Does it feel like Ubicomp?"', s_section))
    story.append(Paragraph('<b>Right — 4 properties, each with a checkmark:</b>', s_section))
    story.append(Paragraph(
        '• Senses — GPS location + live Mapbox traffic, refreshed every time timeline loads', s_bullet))
    story.append(Paragraph(
        '• Infers — classifies delay, identifies when schedule must shift, calculates all times',
        s_bullet))
    story.append(Paragraph(
        '• Adapts — recalculates timeline and reschedules all 5 notifications automatically', s_bullet))
    story.append(Paragraph(
        '• Proacts — pushes to a locked phone before the user has to think about leaving', s_bullet))
    story.append(spacer(0.05))
    story.append(Paragraph(
        'Quote (bottom of slide): "The system embedded itself in the user\'s environment — '
        'it lives on the home screen and acts without being opened."', s_note))
    story.append(rule())

    # ── Slide 11 ────────────────────────────────────────────────────
    story += slide_header(11, 'Challenges & Trade-offs', keep=True,
        note='Keep two-column layout from M2 "Technical Feasibility" slide. Update content.')
    story.append(Paragraph('<b>Left — Challenges faced:</b>', s_section))
    story.append(Paragraph('• Capacitor 6 vs Node 20 compatibility issue', s_bullet))
    story.append(Paragraph('• Xcode build errors (CapacitorCordova framework headers)', s_bullet))
    story.append(Paragraph('• Sign in with Apple requires paid developer account ($99/yr)', s_bullet))
    story.append(Paragraph('• iOS suppresses notifications when app is in foreground', s_bullet))
    story.append(Paragraph('<b>Right — How they were resolved:</b>', s_section))
    story.append(Paragraph('• Used Capacitor 6 (supports Node 18+)', s_bullet))
    story.append(Paragraph(
        '• Added Podfile post-install build setting: CLANG_ALLOW_NON_MODULAR_INCLUDES = YES', s_bullet))
    story.append(Paragraph('• Replaced with simulated login — profile persists identically', s_bullet))
    story.append(Paragraph('• Documented as expected iOS behavior; all testing done with phone locked', s_bullet))
    story.append(rule())

    # ── Slide 12 ────────────────────────────────────────────────────
    story += slide_header(12, "What's Next — Milestone 4 Roadmap", keep=True,
        note='Keep the three-gauge visual from M2 "Future Improvement" slide. Update content.')
    story.append(mini_table([
        ['30% — Near-term (M4)', '60% — Mid-term', '90% — Long-term'],
        ['Apple Calendar auto-import\nMulti-event day support',
         'Smarter adaptation (learn from repeated delays)\nApple Watch / wearable notifications',
         'Oura Ring sleep integration (wake-up based on sleep quality)\nCoursicle assignments + study time blocks'],
    ], col_widths=[2.1*inch, 2.2*inch, 2.2*inch]))
    story.append(rule())

    # ── Slide 13 ────────────────────────────────────────────────────
    story += slide_header(13, 'Thank You — Q&A', keep=True,
        note='No change needed from M2.')
    story.append(Paragraph(
        'Keep the full blue gradient background. Center "Thank you — Q&A?" in white bold text.',
        s_body))
    story.append(rule())

    # ── Summary Table ────────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph('Summary: What Changes vs. Milestone 2', s_summary_h))
    story.append(mini_table([
        ['M2 Slide', 'M3 Action'],
        ['Title', 'Keep — update subtitle to M3'],
        ['Problem & Solution', 'Condense into 1 quick recap slide'],
        ['Quote slide', 'Remove'],
        ['Architecture Overview', 'Replace with "What Was Built" feature table (Slide 4)'],
        ['Data Flow (Sense→Process→Act)', 'Keep — update with real implemented sensors and actions'],
        ['Context-Function Mapping', 'Remove — replaced by live screenshots and demo'],
        ['Interface Design Walkthrough', 'Remove — replaced by Demo + Screenshots (Slides 6 & 7)'],
        ['Prototype Demonstration (Figma)', 'Replace with screen recordings from demo-video-png/'],
        ['Sensors', 'Remove — covered in Sense→Infer→Act and feature table'],
        ['Technical Feasibility & Limitations', 'Keep layout — update with real M3 challenges and fixes'],
        ['Future Improvement', 'Keep gauge visual — update roadmap for M4'],
        ['Thank you / Q&A', 'Keep unchanged'],
    ], col_widths=[3.0*inch, 3.5*inch]))

    story.append(spacer(0.2))
    story.append(Paragraph('Files to Use from demo-video-png/', s_summary_h))
    story.append(mini_table([
        ['File', 'Use in Slide', 'Purpose'],
        ['IMG_4663.PNG', 'Slide 7', 'Timeline with traffic detected'],
        ['IMG_4666.PNG', 'Slide 7', 'Clear roads — normal departure time'],
        ['IMG_4667.PNG', 'Slides 3 & 7', 'Time to Leave notification on home screen'],
        ['IMG_4660.PNG', 'Slides 7 & 9', 'Lock screen — breakfast notification (mislabeled bug example)'],
        ['ScreenRecording ...11-50-28.MP4', 'Slide 6', 'Timeline + traffic alert demo'],
        ['ScreenRecording ...12-20-14.MP4', 'Slide 6', '"Time to Leave" notification on home screen'],
    ], col_widths=[2.5*inch, 1.0*inch, 3.0*inch]))

    doc.build(story)
    print(f'Saved: {out_path}')

if __name__ == '__main__':
    build_pdf()
