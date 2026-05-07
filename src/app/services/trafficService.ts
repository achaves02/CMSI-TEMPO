// LMU main campus coordinates (Doolan Hall area)
const LMU_COORDINATES: [number, number] = [-118.4176, 33.9711]; // [lng, lat]

export interface CommuteResult {
  durationMinutes: number;
  baselineDurationMinutes: number;
  trafficDelayMinutes: number;
  trafficLevel: 'none' | 'light' | 'moderate' | 'heavy';
  summary: string;
  resolvedAddress: string; // what Mapbox understood the address to be
  originCoords: [number, number];
}

/**
 * Geocodes a plain-text address to [longitude, latitude] using Mapbox.
 * Returns coords and the resolved place name for verification.
 */
async function geocodeAddress(address: string, token: string): Promise<{ coords: [number, number]; resolvedAddress: string }> {
  const encoded = encodeURIComponent(address);
  const url = `https://api.mapbox.com/geocoding/v5/mapbox.places/${encoded}.json?access_token=${token}&limit=1&country=US`;

  const res = await fetch(url);
  if (!res.ok) throw new Error(`Geocoding failed: ${res.status}`);

  const data = await res.json();
  if (!data.features?.length) throw new Error(`No location found for: "${address}"`);

  const [lng, lat] = data.features[0].center;
  return { coords: [lng, lat], resolvedAddress: data.features[0].place_name };
}

/**
 * Fetches real commute time from origin to LMU using Mapbox Directions API.
 * Uses the driving-traffic profile for live traffic data.
 */
async function getDrivingDuration(
  origin: [number, number],
  token: string,
  departureTime?: Date,
): Promise<{ duration: number; baselineDuration: number }> {
  const coords = `${origin[0]},${origin[1]};${LMU_COORDINATES[0]},${LMU_COORDINATES[1]}`;

  // With traffic (current or at departure time)
  const trafficUrl = `https://api.mapbox.com/directions/v5/mapbox/driving-traffic/${coords}?access_token=${token}&overview=false`;
  // Without traffic (baseline)
  const baselineUrl = `https://api.mapbox.com/directions/v5/mapbox/driving/${coords}?access_token=${token}&overview=false`;

  const [trafficRes, baselineRes] = await Promise.all([
    fetch(trafficUrl),
    fetch(baselineUrl),
  ]);

  if (!trafficRes.ok) throw new Error(`Directions API error: ${trafficRes.status}`);
  if (!baselineRes.ok) throw new Error(`Directions API error: ${baselineRes.status}`);

  const [trafficData, baselineData] = await Promise.all([
    trafficRes.json(),
    baselineRes.json(),
  ]);

  const duration = Math.ceil((trafficData.routes?.[0]?.duration ?? 3600) / 60);
  const baselineDuration = Math.ceil((baselineData.routes?.[0]?.duration ?? 3600) / 60);

  return { duration, baselineDuration };
}

function classifyTraffic(delayMinutes: number): CommuteResult['trafficLevel'] {
  if (delayMinutes <= 2) return 'none';
  if (delayMinutes <= 8) return 'light';
  if (delayMinutes <= 20) return 'moderate';
  return 'heavy';
}

function buildSummary(result: Omit<CommuteResult, 'summary'>): string {
  if (result.trafficLevel === 'none') {
    return `Clear roads — ${result.durationMinutes} min commute to LMU.`;
  }
  if (result.trafficLevel === 'light') {
    return `Light traffic — ${result.durationMinutes} min commute (${result.trafficDelayMinutes} min longer than usual).`;
  }
  if (result.trafficLevel === 'moderate') {
    return `Moderate traffic — ${result.durationMinutes} min commute (${result.trafficDelayMinutes} min delay).`;
  }
  return `Heavy traffic — ${result.durationMinutes} min commute. ${result.trafficDelayMinutes} min longer than usual. Consider leaving earlier.`;
}

/**
 * Reverse geocodes [longitude, latitude] to a human-readable address using Mapbox.
 */
export async function reverseGeocode(lng: number, lat: number): Promise<string> {
  const token = import.meta.env.VITE_MAPBOX_TOKEN;
  if (!token) throw new Error('VITE_MAPBOX_TOKEN is not set.');
  const url = `https://api.mapbox.com/geocoding/v5/mapbox.places/${lng},${lat}.json?access_token=${token}&limit=1&types=address`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Reverse geocoding failed: ${res.status}`);
  const data = await res.json();
  if (!data.features?.length) throw new Error('No address found at this location.');
  return data.features[0].place_name as string;
}

/**
 * Main entry point. Geocodes the home address and fetches live commute data to LMU.
 */
export async function getCommuteToLMU(
  homeAddress: string,
  departureTime?: Date,
): Promise<CommuteResult> {
  const token = import.meta.env.VITE_MAPBOX_TOKEN;
  if (!token) throw new Error('VITE_MAPBOX_TOKEN is not set in your .env file.');

  const { coords: origin, resolvedAddress } = await geocodeAddress(homeAddress, token);
  const { duration, baselineDuration } = await getDrivingDuration(origin, token, departureTime);

  const delay = Math.max(0, duration - baselineDuration);
  const trafficLevel = classifyTraffic(delay);

  const partial = {
    durationMinutes: duration,
    baselineDurationMinutes: baselineDuration,
    trafficDelayMinutes: delay,
    trafficLevel,
    resolvedAddress,
    originCoords: origin,
  };

  return { ...partial, summary: buildSummary(partial) };
}
