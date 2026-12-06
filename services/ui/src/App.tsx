import { FormEvent, useEffect, useState } from 'react';
import { api, ApiError, Idea, IdeaSnapshot, Profile, rememberSession, Run, Session, validProfile, validSession, validIdea, validIdeaSnapshot, validRun } from './api';
import Preview from './Preview';
import PendingWork from './PendingWork';
import Workflows from './Workflows';

const initial: Profile = { user_id: '', version: 0, skills: [], interests: [], hours_per_week: 10,
  weeks_available: 4, team_size: 2, compute: 'laptop', goal: 'portfolio' };
type Tab = 'Profile' | 'Discover' | 'Validate' | 'History';

export default function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [checking, setChecking] = useState(true);
  const [register, setRegister] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [tab, setTab] = useState<Tab>('Profile');
  const [profile, setProfile] = useState<Profile>(initial);
  const [ideas, setIdeas] = useState<Idea[]>([]);
  const [runs, setRuns] = useState<Run[]>([]);
  const [versions, setVersions] = useState<IdeaSnapshot[]>([]);
  const [preview, setPreview] = useState(false);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [editing, setEditing] = useState<Idea | null>(null);

  async function load() {
    const saved = await api<{profile: unknown}>('/me/profile');
    if (saved.profile !== null && !validProfile(saved.profile)) throw new Error('The saved profile response is invalid.');
    setProfile(saved.profile ?? initial);
    const [ideaList, runList] = await Promise.all([api<{items: Idea[]}>('/ideas'), api<{items: Run[]}>('/runs')]);
    if (!Array.isArray(ideaList.items) || !ideaList.items.every(validIdea) || !Array.isArray(runList.items) || !runList.items.every(validRun)) throw new Error('History response is invalid.');
    setIdeas(ideaList.items); setRuns(runList.items);
  }
  useEffect(() => {
    let active = true;
    api<Session>('/auth/session').then(async value => {
      if (!active) return;
      if (!validSession(value)) throw new Error('Session response is invalid.');
      rememberSession(value); setSession(value); await load();
    }).catch(failure => {
      if (active && !(failure instanceof ApiError && failure.status === 401)) setError(String(failure.message));
    }).finally(() => { if (active) setChecking(false); });
    return () => { active = false; };
  }, []);

  async function perform(work: () => Promise<void>) {
    setBusy(true); setError(''); setNotice('');
    try { await work(); }
    catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Request failed.');
      if (failure instanceof ApiError && failure.status === 401) { setSession(null); rememberSession(null); }
    } finally { setBusy(false); }
  }
  function signIn(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); const form = new FormData(event.currentTarget);
    const credentials = {username: form.get('username'), password: form.get('password')};
    void perform(async () => {
      if (register) await api('/auth/register', 'POST', credentials);
      const current = await api<Session>('/auth/login', 'POST', credentials);
      if (!validSession(current)) throw new Error('Session response is invalid.');
      rememberSession(current); setSession(current); await load(); setNotice('You are signed in.');
    });
  }
  function saveProfile(event: FormEvent) {
    event.preventDefault();
    void perform(async () => {
      // Only editable fields go over the wire. Server owns identity and version.
      const result = await api<{profile: unknown}>('/me/profile', 'PUT', {
        expected_version: profile.version, skills: profile.skills.filter(Boolean),
        interests: profile.interests.filter(Boolean), hours_per_week: profile.hours_per_week,
        weeks_available: profile.weeks_available, team_size: profile.team_size,
        compute: profile.compute, goal: profile.goal});
      if (!validProfile(result.profile)) throw new Error('The saved profile response is invalid.');
      setProfile(result.profile); setNotice(`Profile saved, version ${result.profile.version}. Earlier cached results will not be reused.`);
    });
  }
  function saveIdea(event: FormEvent) {
    event.preventDefault();
    void perform(async () => {
      const result = await api<Idea>(editing ? `/ideas/${editing.id}` : '/ideas', editing ? 'PUT' : 'POST',
        {title, description, expected_version: editing?.version ?? 0});
      if (!validIdea(result)) throw new Error('Saved idea response is invalid.');
      await load(); setEditing(result); setNotice(`Idea saved, version ${result.version}. No agent or model was called.`);
    });
  }
  return <div className="shell">
    <header><a className="brand" href="/">fieldnote<span> / idea lab</span></a><span className="phase">PHASE 04 · DEVELOPMENT</span></header>
    <section className="welcome"><p className="eyebrow">EVIDENCE BEFORE ENTHUSIASM</p><h1>A closer look starts here.</h1>
      <p>Save your skills and ideas. Explore how an evidence-backed decision will look.</p>
      <button className="secondary" onClick={() => setPreview(!preview)}>{preview ? 'Hide screen examples' : 'Explore screen examples'}</button></section>
    {error && <p role="alert" className="error">{error}</p>}
    {notice && <p role="status" className="notice">{notice}</p>}
    {checking ? <p role="status">Checking your session…</p> : !session ? <section className="workbench auth">
      <h2>{register ? 'Create your account' : 'Welcome back'}</h2><p>Accounts and profiles are real. Decision examples are labelled separately.</p>
      <form onSubmit={signIn}><label>Username<input name="username" required minLength={3} maxLength={64} pattern="[a-zA-Z0-9_.-]+" autoComplete="username" /></label>
        <label>Password (12–128 characters)<input name="password" type="password" required minLength={12} maxLength={128} autoComplete={register ? 'new-password' : 'current-password'} /></label>
        <button disabled={busy}>{busy ? 'Please wait…' : register ? 'Create account and sign in' : 'Sign in'}</button></form>
      <button className="secondary" disabled={busy} onClick={() => setRegister(!register)}>{register ? 'I already have an account' : 'Create an account'}</button></section> : <>
      <nav aria-label="Workspace">{(['Profile','Discover','Validate','History'] as Tab[]).map(name => <button key={name} aria-current={tab === name ? 'page' : undefined} className={tab === name ? 'active' : 'secondary'} onClick={() => setTab(name)}>{name}</button>)}
        <button className="secondary" disabled={busy} onClick={() => void perform(async () => {await api('/auth/logout', 'POST', {}); rememberSession(null); setSession(null); setProfile(initial); setIdeas([]); setRuns([]); setVersions([]); setEditing(null); setTitle(''); setDescription('');})}>Sign out</button></nav>
      {tab === 'Profile' && <section className="workbench"><h2>Your working capacity</h2><p>Hours are per person, per week. Saved version: {profile.version || 'not saved'}</p>
        <form onSubmit={saveProfile} className="profile-grid">
          <label>Skills (comma separated)<input value={profile.skills.join(',')} maxLength={500} onChange={e => setProfile({...profile, skills: e.target.value.split(',').map(s => s.trim())})}/></label>
          <label>Interests (comma separated)<input value={profile.interests.join(',')} maxLength={500} onChange={e => setProfile({...profile, interests: e.target.value.split(',').map(s => s.trim())})}/></label>
          <label>Hours per person, per week<input type="number" required min={0} max={168} step="0.5" value={profile.hours_per_week} onChange={e => setProfile({...profile, hours_per_week: Number(e.target.value)})}/></label>
          <label>Weeks available<input type="number" required min={1} max={520} value={profile.weeks_available} onChange={e => setProfile({...profile, weeks_available: Number(e.target.value)})}/></label>
          <label>Team size<input type="number" required min={1} max={100} value={profile.team_size} onChange={e => setProfile({...profile, team_size: Number(e.target.value)})}/></label>
          <label>Compute<select value={profile.compute} onChange={e => setProfile({...profile, compute: e.target.value as Profile['compute']})}><option value="laptop">Laptop</option><option value="free_gpu">Free GPU</option><option value="paid">Paid compute</option></select></label>
          <label>Goal<select value={profile.goal} onChange={e => setProfile({...profile, goal: e.target.value as Profile['goal']})}><option value="portfolio">Portfolio</option><option value="course_project">Course project</option><option value="startup">Startup</option></select></label>
          <p>Total capacity: <strong>{profile.hours_per_week*profile.weeks_available*profile.team_size} hours</strong></p><button disabled={busy}>Save profile</button>
        </form><button className="secondary" disabled={busy} onClick={() => void perform(load)}>Reload saved data</button></section>}
      {(tab === 'Discover' || tab === 'Validate') && <section className="workbench"><h2>{tab === 'Discover' ? 'Find a gap worth working on' : 'Put an idea to the test'}</h2>
        <p>{tab === 'Discover' ? 'Describe an area to explore.' : 'Describe the problem, customer and proposed solution.'} Save a draft here, then run the workflow below.</p>
        <form onSubmit={saveIdea}><label>Idea or search area<input required minLength={3} maxLength={200} value={title} onChange={e => setTitle(e.target.value)}/></label>
          <label>Description<textarea required minLength={10} maxLength={10000} value={description} onChange={e => setDescription(e.target.value)}/></label><button disabled={busy}>Save {editing ? 'new version' : 'draft'}</button></form>
        <button className="secondary" onClick={() => {setEditing(null); setTitle(''); setDescription('');}}>Start a different idea</button>
        {editing && <button disabled={busy || profile.version === 0} onClick={() => void perform(async () => {const run = await api<Run>('/runs', 'POST', {idea_id: editing.id, mode: tab.toLowerCase()}); if (!validRun(run)) throw new Error('Saved run response is invalid.'); await load(); setNotice(run.message);})}>Save pending run</button>}
        <p className="empty">Live integration is pending. Replay runs below test the workflow with labelled synthetic data.</p></section>}
      {tab === 'History' && <section className="workbench"><h2>Your saved work</h2>{ideas.length === 0 && <p>No saved ideas yet. Start with Discover or Validate.</p>}
        {ideas.map(idea => <article key={idea.id}><h3>{idea.title} · v{idea.version}</h3><p>{idea.description}</p><div className="actions"><button className="secondary" onClick={() => {setEditing(idea); setTitle(idea.title); setDescription(idea.description); setTab('Validate');}}>Edit idea</button><button className="secondary" onClick={() => void perform(async () => {const result = await api<{items: IdeaSnapshot[]}>(`/ideas/${idea.id}/versions`); if (!Array.isArray(result.items) || !result.items.every(validIdeaSnapshot)) throw new Error('Version history response is invalid.'); setVersions(result.items);})}>View versions</button></div></article>)}
        {versions.length > 0 && <section aria-label="Idea versions"><h3>Version history</h3>{versions.map(v => <p key={v.id}>Version {v.idea_version}: {v.title} — {v.description}</p>)}</section>}
        <h3>Pending runs</h3>{runs.length === 0 ? <p>No runs saved.</p> : runs.map(run => <p key={run.id}>{run.state}: {run.message} <small>{run.id}</small></p>)}</section>}
      {(tab === 'Discover' || tab === 'Validate' || tab === 'History') && <Workflows key={`${session.user_id}:${tab}`} profile={profile} kind={tab === 'History' ? 'history' : tab === 'Discover' ? 'discover' : 'validate'} title={title} description={description}/>}
      {tab === 'History' && <PendingWork runs={runs}/>}
    </>}
    {preview && <Preview />}
    <footer><span>Built to make decisions explainable.</span><span>CS4032 / Member 1</span></footer>
  </div>;
}
