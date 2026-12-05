export type ThinResult = {
  schema_version: string; fixture: true; phase: 1; profile_id: string;
  available_hours: number; verdict: 'INSUFFICIENT_EVIDENCE'; reason: string; request_id: string;
};
declare global { interface Window { SCD_CONFIG?: { apiBase: string } } }

// Only the CSRF token is in memory. Session credentials stay in an HttpOnly cookie.
let csrf = '';
export type Session = { user_id: string; csrf_token: string; expires_at: number };
export type Profile = { user_id: string; version: number; skills: string[]; interests: string[];
  hours_per_week: number; weeks_available: number; team_size: number;
  compute: 'laptop' | 'free_gpu' | 'paid'; goal: 'startup' | 'portfolio' | 'course_project' };
export type Idea = { id: string; version: number; title: string; description: string };
export type IdeaSnapshot = Idea & { idea_id: string; idea_version: number };
export type Run = { id: string; version: number; state: string; message: string; execution_available: false };
export class ApiError extends Error { constructor(message: string, public status: number) { super(message); } }
export function rememberSession(value: Session | null) { csrf = value?.csrf_token ?? ''; }
export function validSession(value: unknown): value is Session {
  if (!value || typeof value !== 'object') return false;
  const s = value as Session;
  return typeof s.user_id === 'string' && typeof s.csrf_token === 'string' &&
    Number.isFinite(s.expires_at) && s.expires_at > Date.now()/1000;
}
export function validIdea(value: unknown): value is Idea {
  if (!value || typeof value !== 'object') return false;
  const idea = value as Idea;
  return typeof idea.id === 'string' && Number.isInteger(idea.version) && idea.version > 0 &&
    typeof idea.title === 'string' && typeof idea.description === 'string';
}
export function validIdeaSnapshot(value: unknown): value is IdeaSnapshot {
  if (!validIdea(value)) return false;
  const snapshot = value as IdeaSnapshot;
  return typeof snapshot.idea_id === 'string' && Number.isInteger(snapshot.idea_version) && snapshot.idea_version > 0;
}
export function validRun(value: unknown): value is Run {
  if (!value || typeof value !== 'object') return false;
  const run = value as Run;
  return typeof run.id === 'string' && Number.isInteger(run.version) &&
    typeof run.state === 'string' && typeof run.message === 'string' && run.execution_available === false;
}
export async function api<T>(path: string, method = 'GET', payload?: unknown): Promise<T> {
  const base = window.SCD_CONFIG?.apiBase ?? '/api';
  if (!/^\/[\w/-]*$/.test(base)) throw new Error('Runtime API configuration is invalid.');
  let response: Response;
  try {
    response = await fetch(`${base}${path}`, {method, credentials: 'same-origin',
      headers: {'Content-Type': 'application/json', 'X-SCD-Client': 'web', 'X-CSRF-Token': csrf,
        ...(method === 'POST' ? {'Idempotency-Key': crypto.randomUUID()} : {})},
      signal: AbortSignal.timeout(15000), body: payload === undefined ? undefined : JSON.stringify(payload)});
  } catch { throw new Error('Cannot reach the application. Check the connection and try again.'); }
  let body: unknown;
  try { body = await response.json(); } catch { throw new Error('The service returned an unreadable response.'); }
  if (!response.ok) {
    if (response.status === 401) csrf = '';
    const message = typeof body === 'object' && body !== null && 'message' in body && typeof body.message === 'string'
      ? body.message : 'The request could not be completed.';
    throw new ApiError(message, response.status);
  }
  return body as T;
}
export function validProfile(value: unknown): value is Profile {
  if (!value || typeof value !== 'object') return false;
  const p = value as Profile;
  return typeof p.user_id === 'string' && Number.isInteger(p.version) && p.version > 0 &&
    Array.isArray(p.skills) && p.skills.every(s => typeof s === 'string') &&
    Array.isArray(p.interests) && p.interests.every(s => typeof s === 'string') &&
    Number.isFinite(p.hours_per_week) && p.hours_per_week >= 0 && p.hours_per_week <= 168 &&
    Number.isInteger(p.weeks_available) && p.weeks_available > 0 && Number.isInteger(p.team_size) && p.team_size > 0 &&
    ['laptop', 'free_gpu', 'paid'].includes(p.compute) && ['startup', 'portfolio', 'course_project'].includes(p.goal);
}

export async function sendThinRequest(hours: number): Promise<ThinResult> {
  const base = window.SCD_CONFIG?.apiBase ?? '/api';
  if (!/^\/[\w/-]*$/.test(base)) throw new Error('Runtime API configuration is invalid.');
  const response = await fetch(`${base}/dev/roundtrip`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    signal: AbortSignal.timeout(15000),
    body: JSON.stringify({
      schema_version: '0.1.0-draft', idea: 'A small coursework deadline planner',
      profile: { schema_version: '0.1.0-draft', user_id: 'phase1-demo', skills: ['python', 'react'],
        hours_per_week: hours, hours_semantics: 'per_member_per_week', weeks_available: 4,
        team_size: 2, compute: 'laptop', goal: 'portfolio', interests: ['education'], version: 1 },
    }),
  });
  const body = await response.json();
  if (!response.ok) throw new Error(body.message || 'The thin-path services are unavailable.');
  if (body.fixture !== true || body.verdict !== 'INSUFFICIENT_EVIDENCE' ||
      typeof body.available_hours !== 'number' || typeof body.request_id !== 'string') {
    throw new Error('The gateway returned an unexpected response.');
  }
  return body as ThinResult;
}
