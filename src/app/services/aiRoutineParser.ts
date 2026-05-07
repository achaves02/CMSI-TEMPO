export interface ParsedActivity {
  name: string;
  duration: number;
  emoji: string;
  category: 'sleep' | 'hygiene' | 'food' | 'phone' | 'exercise' | 'other';
}

export interface ParsedRoutine {
  activities: ParsedActivity[];
  totalMinutes: number;
  summary: string;
}

const SYSTEM_PROMPT = `You are a morning routine analyzer for a smart scheduling app.

The user will describe their morning in natural language — any wording, any style. Your job is to extract all activities and their durations.

Return ONLY a valid JSON object with this structure:
{
  "activities": [
    {
      "name": "Short activity name (1-3 words)",
      "duration": <integer minutes>,
      "emoji": "<one relevant emoji>",
      "category": "<sleep | hygiene | food | phone | exercise | other>"
    }
  ],
  "summary": "One friendly sentence summarizing what you found."
}

Rules:
- Include any activity where a duration can be inferred (explicit or implied)
- Keep names short and clear: "Shower", "Check Phone", "Make Coffee", "Snooze"
- If the user says something vague like "a while" or "forever", use a reasonable estimate and note it in the summary
- If truly no durations can be determined, return an empty activities array
- Return ONLY the JSON object — no markdown, no explanation, no code blocks`;

function extractJSON(text: string): string {
  // Strip markdown code fences if Claude wraps the response
  const match = text.match(/```(?:json)?\s*([\s\S]*?)```/);
  if (match) return match[1].trim();
  return text.trim();
}

export async function parseRoutineWithAI(routineText: string): Promise<ParsedRoutine> {
  const apiKey = import.meta.env.VITE_ANTHROPIC_API_KEY;

  if (!apiKey) {
    throw new Error('VITE_ANTHROPIC_API_KEY is not set in your .env file.');
  }

  const response = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-api-key': apiKey,
      'anthropic-version': '2023-06-01',
      'anthropic-dangerous-direct-browser-access': 'true',
    },
    body: JSON.stringify({
      model: 'claude-haiku-4-5-20251001',
      max_tokens: 1024,
      system: SYSTEM_PROMPT,
      messages: [{ role: 'user', content: routineText }],
    }),
  });

  if (!response.ok) {
    const err = await response.text();
    throw new Error(`Anthropic API error ${response.status}: ${err}`);
  }

  const data = await response.json();
  const rawText = data.content?.[0]?.text ?? '{}';
  const parsed = JSON.parse(extractJSON(rawText));

  const activities: ParsedActivity[] = parsed.activities ?? [];
  const totalMinutes = activities.reduce((sum, a) => sum + (a.duration ?? 0), 0);

  return {
    activities,
    totalMinutes,
    summary: parsed.summary ?? `Found ${activities.length} activities.`,
  };
}
