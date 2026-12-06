import { useState } from 'react';
import fixtures from './phase02-fixtures.json';

const labels: Record<string, string> = {demand_pain: 'Demand / pain', competition: 'Competition', differentiation: 'Differentiation', feasibility: 'Feasibility', risk: 'Risk', learning: 'Learning'};
function safeUrl(value: string) { try { const u = new URL(value); return ['http:', 'https:'].includes(u.protocol) ? value : undefined; } catch { return undefined; } }

export default function Preview() {
  const [index, setIndex] = useState(0);
  const [approval, setApproval] = useState(false);
  const [decision, setDecision] = useState('');
  const [challenge, setChallenge] = useState('');
  const [challenged, setChallenged] = useState(false);
  const [whatif, setWhatif] = useState(false);
  const [empty, setEmpty] = useState(false);
  const current = fixtures[index];
  const verdict = current.verdict;
  const previous = fixtures[0].verdict;
  return <section className="preview workbench" aria-label="Development screen examples">
    <p className="fixture-banner">DEVELOPMENT FIXTURES · Invented examples, no live evidence, model calls or spending.</p>
    <h2>Decision screen examples</h2>
    <label>Example decision<select value={index} onChange={e => {setIndex(Number(e.target.value)); setWhatif(false);}}>{fixtures.map((f, i) => <option key={i} value={i}>{f.verdict.verdict} / {f.verdict.stability}</option>)}</select></label>
    <section aria-label="Discover example"><h3>Discover ranked results</h3><button className="secondary" onClick={() => setEmpty(!empty)}>{empty ? 'Show example results' : 'Show no-results example'}</button>
      {empty ? <p>No matching evidence. Try a clearer problem or a broader area.</p> : <ol><li>Coursework deadline planner — example rank 1</li><li>Study group organiser — example rank 2</li></ol>}</section>
    <section aria-label="Agent events"><h3>Agent activity · example timeline</h3><ol><li>Profile loaded</li><li>Scout: example evidence selected</li><li>Analyst: clarification needed</li><li>Paused before a hosted request</li></ol>
      <p>No agents are running in this preview.</p><button className="secondary" onClick={() => {setApproval(true); setDecision('');}}>Preview approval request</button>{decision && <p role="status">{decision}</p>}</section>
    {approval && <div role="dialog" aria-modal="true" aria-labelledby="approval-title" className="approval"><h3 id="approval-title">Allow this example request?</h3><p>Estimated cost: $0.00 · Estimated quota: 1 request, 200 tokens.</p><p>Example remaining cap: 5 requests, 1,000 tokens. These are invented values. No budget is reserved.</p><div className="actions"><button autoFocus onClick={() => {setApproval(false); setDecision('Example approved. No request was sent.');}}>Approve example</button><button className="secondary" onClick={() => {setApproval(false); setDecision('Example declined. No request was sent.');}}>Decline example</button></div></div>}
    <section aria-label="Verdict card"><p className="eyebrow">EXAMPLE · VERSION {verdict.version}</p><h3>{verdict.verdict}</h3><p>Stability: <strong>{verdict.stability}</strong> · Weighted score: {verdict.score ?? 'unavailable'} / 100 · Confidence: {verdict.confidence ?? 'unavailable'}</p>
      <h4>Why this result?</h4>{Object.entries(verdict.gates).map(([name, gate]) => <p key={name}><strong>{name}: {gate.status}</strong> — {gate.reason}</p>)}
      {verdict.verdict === 'INSUFFICIENT_EVIDENCE' && <p>More independent evidence is needed. Missing information is not a negative score.</p>}
      <p>Thresholds: GO at {verdict.thresholds.T_go}; NO-GO below {verdict.thresholds.T_no}; first-five floor {verdict.thresholds.floor}. Weakest dimension: {verdict.weakest_dimension ? labels[verdict.weakest_dimension] : 'unknown'}.</p>
      <table><caption>Six-dimension comparison · illustrative values</caption><thead><tr><th>Dimension</th><th>Current / 5</th><th>Confidence</th><th>Weight</th><th>Example v1 / 5</th></tr></thead><tbody>{verdict.scores.map((score, i) => {const old = previous.scores[i]; return <tr key={score.dimension}><th>{labels[score.dimension]}</th><td>{'score' in score ? score.score : 'Abstained'}</td><td>{'confidence' in score ? score.confidence : 'Unknown'}</td><td>{verdict.weights[score.dimension as keyof typeof verdict.weights]}%</td><td>{'score' in old ? old.score : 'Abstained'}</td></tr>;})}</tbody></table>
      <h4>Sources · illustrative links only</h4>{current.evidence.map(item => <article key={item.evidence_id}><a href={safeUrl(item.url)} target="_blank" rel="noopener noreferrer">{item.source}</a><p>{item.quote}</p><small>{item.evidence_id} · snapshot {item.snapshot_version}</small></article>)}
      <h4>Reasoning by dimension</h4>{verdict.scores.map(s => <p key={s.dimension}><strong>{labels[s.dimension]}:</strong> {s.reason}</p>)}
      <h4>Version details</h4><dl>{Object.entries(verdict.versions).map(([name, value]) => <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}</dl>
      <h4>Challenge this assessment</h4><form onSubmit={e => {e.preventDefault(); setChallenged(true);}}><label>Challenge or missing evidence<textarea value={challenge} minLength={5} maxLength={2000} required onChange={e => setChallenge(e.target.value)}/></label><button>Preview challenge response</button></form>{challenged && <p role="status">Example response: additional evidence would be reviewed before any score changes. This challenge was not saved or sent to an agent.</p>}
      <h4>What would make this GO?</h4><p>Collect missing evidence before suggesting score changes.</p><button className="secondary" onClick={() => setWhatif(true)}>Preview what-if version 2</button>{whatif && <p role="status">Example version 2: reduce scope and re-estimate effort. New evidence and rescoring are required; no GO is promised.</p>}
      <h4>History · example only</h4><p>v1: initial assessment · v2: proposed scope change{whatif ? ' selected' : ''}. Real saved ideas have their own history above.</p>
    </section>
  </section>;
}
