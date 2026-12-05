import { FormEvent, useState } from 'react';
import { sendThinRequest, ThinResult } from './api';

export default function ThinPreview() {
  const [hours, setHours] = useState(10);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<ThinResult | null>(null);
  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError(''); setResult(null);
    try { setResult(await sendThinRequest(hours)); }
    catch (failure) { setError(failure instanceof Error ? failure.message : 'Request failed.'); }
    finally { setBusy(false); }
  }
  return <div className="shell">
    <header><a className="brand" href="/">fieldnote<span> / idea lab</span></a><span className="phase">PHASE 01 Â· DEVELOPMENT</span></header>
    <main>
      <section className="intro">
        <p className="eyebrow">EVIDENCE BEFORE ENTHUSIASM</p>
        <h1>A good idea deserves<br />a closer look.</h1>
        <p className="lede">Explore a project that fits your skills, your time, and the evidence. Weâ€™re building the connection between those three.</p>
        <div className="journeys"><div><span>01 / DISCOVER</span><p>Find a gap worth working on.</p></div><div><span>02 / VALIDATE</span><p>Put an idea to the test.</p></div></div>
        <aside><strong>A working connection, not a working judge.</strong><p>This development preview tests UI â†’ gateway â†’ profile storage â†’ verdict service. Accounts, retrieval and scoring arrive in later phases.</p></aside>
      </section>
      <section className="workbench" aria-labelledby="preview-title">
        <div className="card-head"><span className="eyebrow">CONNECTION PREVIEW</span><span className="dot" aria-hidden="true" /></div>
        <h2 id="preview-title">Your first field test</h2>
        <p className="subtle">A fixed sample idea: coursework deadline planner.</p>
        <form onSubmit={submit}>
          <label htmlFor="hours">Hours per person, per week</label>
          <input id="hours" type="number" min="0" max="168" step="1" required value={hours} onChange={event => setHours(Number(event.target.value))} />
          <div className="facts"><span><strong>4</strong> weeks</span><span><strong>2</strong> people</span><span><strong>{hours*8}</strong> total hours</span></div>
          <button type="submit" disabled={busy}>{busy ? 'Checking the connectionâ€¦' : 'Test the thin path'}<span aria-hidden="true">â†—</span></button>
        </form>
        {error && <p role="alert" className="error">{error}</p>}
        {result ? <div role="status" className="result"><span className="eyebrow">TRANSPORT FIXTURE Â· NOT AN ASSESSMENT</span><h3>Insufficient evidence</h3><p>{result.reason}</p><dl><dt>Available hours</dt><dd>{result.available_hours}</dd><dt>Request ID</dt><dd className="request-id">{result.request_id}</dd></dl></div>
          : !error && <div className="empty"><span aria-hidden="true">â—Ž</span><p>No verdict yet.<br /><small>Run the connection test to see the fixture response.</small></p></div>}
        <p className="footnote">Development profile only. No login, model call or live evidence retrieval.</p>
      </section>
    </main>
    <footer><span>Built to make decisions explainable.</span><span>CS4032 / Member 1 scaffold</span></footer>
  </div>;
}
