import { FormEvent, useEffect, useState } from 'react';
import { api, Run } from './api';

type Approval = {id: string; version: number; status: string; run_id: string;
  estimated_tokens?: number; estimated_cost_usd?: number; estimated_requests?: number};
type Conversation = {version: number; messages: {role: string; text: string}[]};
function validConversation(value: Conversation) {
  return value && Number.isInteger(value.version) && Array.isArray(value.messages) &&
    value.messages.every(m => typeof m.role === 'string' && typeof m.text === 'string');
}
export default function PendingWork({runs}: {runs: Run[]}) {
  const [approvals, setApprovals] = useState<Approval[]>([]);
  const [selected, setSelected] = useState<Run | null>(null);
  const [conversation, setConversation] = useState<Conversation | null>(null);
  const [message, setMessage] = useState('');
  const [approval, setApproval] = useState<Approval | null>(null);
  const [error, setError] = useState('');
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  async function refresh() {
    const result = await api<{items: Approval[]}>('/approvals');
    if (!Array.isArray(result.items) || !result.items.every(a => a && typeof a.id === 'string' &&
      typeof a.run_id === 'string' && Number.isInteger(a.version) && typeof a.status === 'string' &&
      [a.estimated_tokens, a.estimated_cost_usd, a.estimated_requests].every(v => v === undefined ||
        typeof v === 'number' && Number.isFinite(v) && v >= 0))) throw new Error('Approval list response is invalid.');
    setApprovals(result.items.filter(a => a.status === 'pending'));
  }
  useEffect(() => {void refresh().catch(f => setError(f.message));}, []);
  async function perform(work: () => Promise<void>) {
    setBusy(true); setError(''); setStatus('');
    try {await work();} catch (f) {setError(f instanceof Error ? f.message : 'Request failed.');}
    finally {setBusy(false);}
  }
  function clarify(event: FormEvent) {
    event.preventDefault();
    if (!selected || !conversation) return;
    void perform(async () => {
      const saved = await api<Conversation>(`/runs/${selected.id}/conversation`, 'POST',
        {expected_version: conversation.version, message});
      if (!validConversation(saved)) throw new Error('Conversation response is invalid.');
      setConversation(saved); setMessage(''); setStatus('Clarification saved. Agent execution is pending.');
    });
  }
  return <section className="workbench" aria-label="Saved pending work"><h2>Pending work</h2>
    {error && <p role="alert" className="error">{error}</p>}{status && <p role="status">{status}</p>}
    <h3>Run activity</h3>{runs.length === 0 ? <p>No saved runs.</p> : runs.map(run => <article key={run.id}><p>{run.state}: {run.message}</p><button className="secondary" disabled={busy} onClick={() => void perform(async () => {
      const result = await api<Conversation>(`/runs/${run.id}/conversation`);
      if (!validConversation(result)) throw new Error('Conversation response is invalid.');
      setConversation(result); setSelected(run);
    })}>Open conversation {run.id.slice(0, 8)}</button></article>)}
    {selected && conversation && <section aria-label="Saved conversation"><h3>Clarification · version {conversation.version}</h3>{conversation.messages.map((m, i) => <p key={i}>{m.role}: {m.text}</p>)}
      <form onSubmit={clarify}><label>Reply to clarification<textarea required maxLength={2000} value={message} onChange={e => setMessage(e.target.value)}/></label><button disabled={busy}>Save clarification</button></form></section>}
    <h3>Approval requests</h3>{approvals.length === 0 ? <p>No pending approval requests.</p> : approvals.map(item => <button key={item.id} className="secondary" onClick={() => setApproval(item)}>Review request {item.id.slice(0, 8)}</button>)}
    {approval && <div role="dialog" aria-modal="true" aria-labelledby="saved-approval-title" className="approval"><h3 id="saved-approval-title">Review saved approval</h3><p>Run: {approval.run_id}</p><p>Estimated cost: {approval.estimated_cost_usd === undefined ? 'not supplied' : `$${approval.estimated_cost_usd.toFixed(4)}`}; tokens: {approval.estimated_tokens ?? 'not supplied'}; requests: {approval.estimated_requests ?? 'not supplied'}.</p><p>This saves your decision. Execution and budget reservation are pending the agent integration.</p><div className="actions">{(['approved','declined'] as const).map(decision => <button key={decision} disabled={busy} onClick={() => void perform(async () => {
      await api(`/approvals/${approval.id}/decision`, 'POST', {expected_version: approval.version, decision});
      setApproval(null); await refresh(); setStatus(`Decision saved: ${decision}. No request was executed.`);
    })}>{decision === 'approved' ? 'Approve saved request' : 'Decline saved request'}</button>)}<button className="secondary" disabled={busy} onClick={() => setApproval(null)}>Close</button></div></div>}
  </section>;
}
