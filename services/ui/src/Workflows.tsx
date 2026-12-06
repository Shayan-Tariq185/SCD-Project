import { FormEvent, useEffect, useState } from 'react';
import { api, Profile } from './api';

type Decision = {score: number | null; verdict: string; stability: string; reason: string;
  confidence: number; weights: Record<string, number>; gates: Record<string, {status: string; reason: string}>;
  scores: unknown; sensitivity: unknown; what_would_make_go: unknown};
type Result = {candidate: {title: string}; request: {scores: {dimension: string; score?: number; reason: string}[];
  evidence: {evidence_id: string; quote: string; url: string; source: string}[]}; decision: Decision};
type Workflow = {id: string; version: number; state: string; mode: 'replay' | 'live'; notice: string;
  spent: Record<string, number>; reserved: Record<string, number>; caps: Record<string, number>;
  question?: {id: string; text: string}; approval?: {id: string; proposed_caps: Record<string, number>; expires_at: number};
  artifacts: {results?: Result[]; failure?: string; critic_feedback?: string | null}};
export function validWorkflow(value: unknown): value is Workflow {
  if (!value || typeof value !== 'object') return false;
  const run = value as Workflow;
  const budget = (value: unknown): boolean => !!value && typeof value === 'object' &&
    !Array.isArray(value) && typeof (value as Record<string, unknown>).requests === 'number' &&
    Object.values(value).every(n => typeof n === 'number' && Number.isFinite(n) && n >= 0);
  const resultValid = (result: Result): boolean => !!result?.candidate && typeof result.candidate.title === 'string' &&
    !!result.request && Array.isArray(result.request.scores) && result.request.scores.every(s =>
      typeof s.dimension === 'string' && typeof s.reason === 'string' && (s.score === undefined || Number.isFinite(s.score))) &&
    Array.isArray(result.request.evidence) && result.request.evidence.every(e => typeof e.evidence_id === 'string' &&
      typeof e.quote === 'string' && typeof e.source === 'string' && /^https?:\/\//.test(e.url)) &&
    !!result.decision && typeof result.decision.reason === 'string' && !!result.decision.weights &&
    ['GO','PIVOT','NO-GO','INSUFFICIENT_EVIDENCE'].includes(result.decision.verdict) &&
    ['STABLE','BORDERLINE'].includes(result.decision.stability);
  return typeof run.id === 'string' && /^[a-f0-9]{32}$/.test(run.id) &&
    Number.isInteger(run.version) && run.version > 0 && typeof run.state === 'string' &&
    ['replay', 'live'].includes(run.mode) && typeof run.notice === 'string' &&
    budget(run.spent) && budget(run.reserved) && budget(run.caps) && !!run.artifacts &&
    (run.artifacts.results === undefined || (Array.isArray(run.artifacts.results) && run.artifacts.results.every(resultValid))) &&
    (!run.question || (typeof run.question.id === 'string' && typeof run.question.text === 'string')) &&
    (!run.approval || (typeof run.approval.id === 'string' && budget(run.approval.proposed_caps) && Number.isFinite(run.approval.expires_at)));
}

export default function Workflows({profile, kind, title = '', description = ''}:
  {profile: Profile; kind: 'discover' | 'validate' | 'history'; title?: string; description?: string}) {
  const [items, setItems] = useState<Workflow[]>([]);
  const [run, setRun] = useState<Workflow | null>(null);
  const [customer, setCustomer] = useState('');
  const [answer, setAnswer] = useState('');
  const [revision, setRevision] = useState('');
  const [limit, setLimit] = useState(24);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [events, setEvents] = useState<{sequence: number; summary: string}[]>([]);
  const [comparison, setComparison] = useState<Workflow | null>(null);
  const terminal = (value: Workflow) => ['COMPLETED', 'FAILED', 'CANCELLED'].includes(value.state);

  async function perform(work: () => Promise<void>) {
    setBusy(true); setError('');
    try { await work(); } catch (failure) { setError(failure instanceof Error ? failure.message : 'Workflow failed'); }
    finally { setBusy(false); }
  }
  function accept(value: unknown) {
    if (!validWorkflow(value)) throw new Error('Workflow response is invalid');
    setRun(value);
  }
  useEffect(() => {
    let active = true;
    api<{items: unknown[]}>('/workflows').then(value => {
      if (!Array.isArray(value.items) || !value.items.every(validWorkflow)) throw new Error('Workflow history is invalid');
      if (active) setItems(value.items);
    }).catch(failure => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, []);
  const runId = run?.id;
  useEffect(() => {
    if (!runId) return;
    let active = true;
    setEvents([]);
    const base = window.SCD_CONFIG?.apiBase ?? '/api';
    if (!/^\/[\w/-]*$/.test(base)) return;
    const source = new EventSource(`${base}/workflows/${runId}/events`);
    const refresh = async () => {
      try {
        const value = await api<unknown>(`/workflows/${runId}`);
        if (!validWorkflow(value)) throw new Error('Workflow response is invalid');
        if (active) { setRun(value); if (terminal(value)) source.close(); }
      } catch (failure) {
        source.close();
        if (active) setError(failure instanceof Error ? failure.message : 'Reconnect failed');
      }
    };
    source.addEventListener('progress', event => {
      try {
        const value = JSON.parse((event as MessageEvent).data);
        if (!Number.isInteger(value.sequence) || typeof value.summary !== 'string') throw new Error();
        if (active) setEvents(old => old.some(e => e.sequence === value.sequence) ? old : [...old, value].slice(-100));
        void refresh();
      } catch { if (active) setError('Progress event was invalid; reload this run'); }
    });
    // Polling also recovers from a proxy dropping the stream. EventSource itself sends Last-Event-ID.
    const timer = window.setInterval(() => { void refresh(); }, 5000);
    void refresh();
    return () => { active = false; source.close(); window.clearInterval(timer); };
  }, [runId]);

  function start(event: FormEvent) {
    event.preventDefault();
    void perform(async () => accept(await api(kind === 'discover' ? '/discover' : '/workflows', 'POST', {
      profile_version: profile.version, title, description, query: kind === 'discover' ? title : undefined,
      customer: customer || undefined, caps: {requests: limit, tokens: 20000, pages: 20, steps: 60, cost_usd: 0}
    })));
  }
  async function mutate(action: string, extra: object) {
    if (run) accept(await api(`/workflows/${run.id}/${action}`, 'POST', {expected_version: run.version, ...extra}));
  }
  return <section className="workbench" aria-label="Workflow execution">
    <h2>{kind === 'history' ? 'Workflow history' : 'Run the workflow'}</h2>
    <p>Development deployment uses synthetic replay. Live model and evidence integration is pending.</p>
    {error && <p role="alert" className="error">{error}</p>}
    {kind !== 'history' && <form onSubmit={start}>
      <label>First users (optional; the workflow will ask if missing)<input maxLength={500} value={customer} onChange={e => setCustomer(e.target.value)}/></label>
      <label>Request cap<input type="number" min={0} max={100} required value={limit} onChange={e => setLimit(Number(e.target.value))}/></label>
      <button disabled={busy || profile.version < 1 || title.length < 3 || (kind === 'validate' && description.length < 10)}>Start {kind === 'discover' ? 'discovery' : 'validation'}</button>
    </form>}
    <div className="actions">{items.map(item => <button className="secondary" key={item.id} onClick={() => void perform(async () => accept(await api(`/workflows/${item.id}`)))}>{item.state} · {item.id.slice(0,8)}</button>)}</div>
    {run && <article><p className="eyebrow">{run.mode === 'replay' ? 'SYNTHETIC REPLAY · NO MODEL CALLS' : 'LIVE WORKFLOW'}</p>
      <h3>{run.state} · revision {run.version}</h3><p>{run.notice}</p>
      <p>Requests: {run.spent.requests} used, {run.reserved.requests} held, {run.caps.requests} cap. Cost: ${run.spent.cost_usd}.</p>
      {run.question && <form onSubmit={e => {e.preventDefault(); void perform(() => mutate('answer', {question_id: run.question?.id, answer}));}}>
        <label>{run.question.text}<textarea required minLength={2} maxLength={2000} value={answer} onChange={e => setAnswer(e.target.value)}/></label><button disabled={busy}>Save answer and continue</button></form>}
      {run.approval && <section><h4>Approval required before another dispatch</h4>
        <p>Proposed resource caps: {JSON.stringify(run.approval.proposed_caps)}. Expires {new Date(run.approval.expires_at*1000).toLocaleTimeString()}.</p>
        {(['approved','declined'] as const).map(decision => <button key={decision} disabled={busy} onClick={() => void perform(() => mutate('approval', {approval_id: run.approval?.id, decision}))}>{decision === 'approved' ? 'Approve extra resources' : 'Decline and cancel'}</button>)}</section>}
      {!terminal(run) && <button className="secondary" disabled={busy} onClick={() => void perform(() => mutate('cancel', {}))}>Cancel workflow</button>}
      {run.artifacts.failure && <p role="alert">{run.artifacts.failure}</p>}
      {typeof run.artifacts.critic_feedback === 'string' && <p>{run.artifacts.critic_feedback}</p>}
      {run.artifacts.results?.map((result, i) => <section key={i} aria-label="Workflow decision">
        <h3>{result.candidate.title}: {result.decision.verdict} · {result.decision.score ?? 'unscored'}</h3>
        <p>{result.decision.reason} · Stability: {result.decision.stability} · Confidence: {result.decision.confidence}</p>
        <table><thead><tr><th>Dimension</th><th>Weight</th><th>Score</th><th>Reason</th></tr></thead><tbody>{result.request.scores.map(score => <tr key={score.dimension}><td>{score.dimension}</td><td>{result.decision.weights[score.dimension]}</td><td>{score.score ?? 'Abstained'}</td><td>{score.reason}</td></tr>)}</tbody></table>
        <details><summary>Gates and sensitivity</summary><pre>{JSON.stringify({gates: result.decision.gates, sensitivity: result.decision.sensitivity, whatif: result.decision.what_would_make_go}, null, 2)}</pre></details>
        <details><summary>Quoted evidence</summary>{result.request.evidence.map(evidence => <blockquote key={evidence.evidence_id}>{evidence.quote}<br/><a href={evidence.url} target="_blank" rel="noreferrer">{evidence.source} · {evidence.evidence_id}</a></blockquote>)}</details>
      </section>)}
      {run.state === 'COMPLETED' && <section><label>Supported objection or concrete revised scope<textarea value={revision} minLength={5} maxLength={2000} onChange={e => setRevision(e.target.value)}/></label>
          <p>Scope changes are rescored. Suggested scores are never applied directly. For a cited challenge, use a dimension prefix and an evidence ID, for example: competition: your objection [evidence ID].</p>
        {(['challenge','whatif'] as const).map(action => <button className="secondary" key={action} disabled={busy || revision.length < 5} onClick={() => void perform(() => mutate(action, {source_run_id: run.id, text: revision}))}>{action === 'challenge' ? 'Challenge decision' : 'Apply revised scope and rescore'}</button>)}</section>}
      {run.state === 'COMPLETED' && <section><label>Compare with another completed run<select value={comparison?.id ?? ''} onChange={e => {
        const id = e.target.value;
        if (!id) {setComparison(null); return;}
        void perform(async () => { const value = await api<unknown>(`/workflows/${id}`); if (!validWorkflow(value)) throw new Error('Comparison response invalid'); setComparison(value); });
      }}><option value="">Choose a run</option>{items.filter(item => item.state === 'COMPLETED' && item.id !== run.id).map(item => <option key={item.id} value={item.id}>{item.id.slice(0,8)} · {item.mode}</option>)}</select></label>
        {comparison?.artifacts.results?.[0] && run.artifacts.results?.[0] && <table aria-label="Six dimension comparison"><thead><tr><th>Dimension</th><th>This run</th><th>Compared run</th></tr></thead><tbody>{run.artifacts.results[0].request.scores.map(score => <tr key={score.dimension}><td>{score.dimension}</td><td>{score.score ?? 'Abstained'}</td><td>{comparison.artifacts.results?.[0]?.request.scores.find(s => s.dimension === score.dimension)?.score ?? 'Abstained'}</td></tr>)}</tbody></table>}
      </section>}
      <details><summary>Operational activity</summary><ol>{events.map(event => <li key={event.sequence}>{event.sequence}: {event.summary}</li>)}</ol></details>
    </article>}
  </section>;
}
