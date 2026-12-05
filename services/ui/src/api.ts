export type ThinResult = {
  schema_version: string; fixture: true; phase: 1; profile_id: string;
  available_hours: number; verdict: 'INSUFFICIENT_EVIDENCE'; reason: string; request_id: string;
};
declare global { interface Window { SCD_CONFIG?: { apiBase: string } } }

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
