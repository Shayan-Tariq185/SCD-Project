import { fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import App from './App';
import Preview from './Preview';
import { api, rememberSession } from './api';
import PendingWork from './PendingWork';

afterEach(() => {vi.unstubAllGlobals(); rememberSession(null);});
const saved = {user_id: 'alice', version: 1, skills: ['python'], interests: ['education'],
  hours_per_week: 10, weeks_available: 4, team_size: 2, compute: 'laptop', goal: 'portfolio',
  schema_version: '0.1.0-draft', hours_semantics: 'per_member_per_week'};
function replies(path: string) {
  if (path.endsWith('/auth/session')) return {user_id: 'alice', csrf_token: 'csrf-test', expires_at: 9999999999};
  if (path.endsWith('/me/profile')) return {profile: saved};
  return {items: []};
}
it('restores a session, saves editable fields with CSRF and displays incremented version', async () => {
  const mock = vi.fn(async (path: string, options: RequestInit) => ({ok: true, status: 200,
    json: async () => options.method === 'PUT' ? {profile: {...saved, version: 2}} : replies(path)}));
  vi.stubGlobal('fetch', mock);
  render(<App/>);
  await screen.findByRole('button', {name: 'Save profile'});
  fireEvent.click(screen.getByRole('button', {name: 'Save profile'}));
  expect(await screen.findByRole('status')).toHaveTextContent('Profile saved, version 2');
  const request = mock.mock.calls.find(([, options]) => options.method === 'PUT')!;
  const body = JSON.parse(request[1].body as string);
  expect(body.expected_version).toBe(1);
  expect(body.user_id).toBeUndefined(); expect(body.schema_version).toBeUndefined();
  expect(request[1].credentials).toBe('same-origin');
  expect(request[1].headers).toMatchObject({'X-CSRF-Token': 'csrf-test'});
});
it('shows signed-out form without treating an expired session as an outage', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => ({ok: false, status: 401, json: async () => ({message: 'Please log in again'})})));
  render(<App/>);
  expect(await screen.findByRole('button', {name: 'Sign in'})).toBeEnabled();
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', {name: 'Create an account'}));
  expect(screen.getByRole('heading', {name: 'Create your account'})).toBeInTheDocument();
});
it('renders a service failure and malformed profile as understandable errors', async () => {
  vi.stubGlobal('fetch', vi.fn(async (path: string) => ({ok: true, status: 200,
    json: async () => path.endsWith('/auth/session') ? replies(path) : {profile: {hours_per_week: 'bad'}}})));
  render(<App/>);
  expect(await screen.findByRole('alert')).toHaveTextContent('saved profile response is invalid');
});
it('shows an empty history and keeps real drafts separate from examples', async () => {
  vi.stubGlobal('fetch', vi.fn(async (path: string) => ({ok: true, status: 200, json: async () => replies(path)})));
  render(<App/>);
  await screen.findByRole('button', {name: 'History'});
  fireEvent.click(screen.getByRole('button', {name: 'History'}));
  expect(screen.getByText(/No saved ideas yet/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', {name: 'Discover'}));
  expect(screen.getByText(/Save a draft here, then run the workflow below/)).toBeInTheDocument();
});

it('labels immutable snapshots using idea_version rather than their storage record version', async () => {
  const idea = {id: 'idea-a', version: 2, title: 'Planner', description: 'Smaller scope'};
  const snapshots = [1,2].map(n => ({...idea, id: `idea-a:${n}`, version: 1,
    idea_id: 'idea-a', idea_version: n, description: n === 1 ? 'Original scope' : 'Smaller scope'}));
  vi.stubGlobal('fetch', vi.fn(async (path: string) => ({ok: true, status: 200,
    json: async () => path.endsWith('/ideas/idea-a/versions') ? {items: snapshots}
      : path.endsWith('/ideas') ? {items: [idea]} : replies(path)})));
  render(<App/>);
  fireEvent.click(await screen.findByRole('button', {name: 'History'}));
  fireEvent.click(screen.getByRole('button', {name: 'View versions'}));
  const history = await screen.findByRole('region', {name: 'Idea versions'});
  expect(within(history).getByText('Version 1: Planner — Original scope')).toBeInTheDocument();
  expect(within(history).getByText('Version 2: Planner — Smaller scope')).toBeInTheDocument();
});
it.each([['0', 'GO', 'STABLE'], ['1', 'PIVOT', 'BORDERLINE'], ['2', 'NO-GO', 'STABLE'], ['3', 'INSUFFICIENT_EVIDENCE', 'BORDERLINE']])('renders example %s with six dimensions and source links', (index, label, stability) => {
  render(<Preview/>);
  fireEvent.change(screen.getByLabelText('Example decision'), {target: {value: index}});
  const card = screen.getByRole('region', {name: 'Verdict card'});
  expect(within(card).getByRole('heading', {name: label})).toBeInTheDocument();
  expect(within(card).getByText(stability, {exact: true})).toBeInTheDocument();
  expect(within(card).getAllByRole('row')).toHaveLength(7);
  expect(within(card).getByRole('link')).toHaveAttribute('rel', 'noopener noreferrer');
  expect(screen.getByText(/Invented examples, no live evidence/)).toBeInTheDocument();
});
it('handles approval, no results, challenge and what-if without API calls', () => {
  const mock = vi.fn(); vi.stubGlobal('fetch', mock);
  render(<Preview/>);
  fireEvent.click(screen.getByRole('button', {name: 'Preview approval request'}));
  expect(screen.getByRole('dialog')).toHaveTextContent('200 tokens');
  fireEvent.click(screen.getByRole('button', {name: 'Decline example'}));
  expect(screen.getByRole('status')).toHaveTextContent('declined');
  fireEvent.click(screen.getByRole('button', {name: 'Show no-results example'}));
  expect(screen.getByText(/No matching evidence/)).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText('Challenge or missing evidence'), {target: {value: 'More sources needed'}});
  fireEvent.click(screen.getByRole('button', {name: 'Preview challenge response'}));
  expect(screen.getByText(/additional evidence would be reviewed/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', {name: 'Preview what-if version 2'}));
  expect(screen.getByText(/no GO is promised/)).toBeInTheDocument();
  expect(mock).not.toHaveBeenCalled();
});
it('rejects unreadable responses and unsafe runtime configuration', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => ({ok: true, json: async () => {throw new Error('html');}})));
  await expect(api('/me/profile')).rejects.toThrow('unreadable response');
  window.SCD_CONFIG = {apiBase: 'https://example.org'};
  await expect(api('/me/profile')).rejects.toThrow('configuration is invalid');
  delete window.SCD_CONFIG;
});

it('loads a saved approval, displays estimates and saves only an explicit decision', async () => {
  const approval = {id: 'approval-a', version: 2, run_id: 'run-a', status: 'pending', estimated_cost_usd: 0, estimated_tokens: 200};
  const mock = vi.fn(async (_path: string, options: RequestInit) => ({ok: true, status: 200,
    json: async () => options.method === 'POST' ? {...approval, status: 'declined'} : {items: [approval]}}));
  vi.stubGlobal('fetch', mock);
  render(<PendingWork runs={[]}/>);
  fireEvent.click(await screen.findByRole('button', {name: /Review request/}));
  expect(screen.getByRole('dialog')).toHaveTextContent('200');
  fireEvent.click(screen.getByRole('button', {name: 'Decline saved request'}));
  expect(await screen.findByRole('status')).toHaveTextContent('Decision saved: declined');
  const sent = mock.mock.calls.find(([, options]) => options.method === 'POST')!;
  expect(sent[0]).toBe('/api/approvals/approval-a/decision');
  expect(JSON.parse(sent[1].body as string)).toEqual({expected_version: 2, decision: 'declined'});
});
it('restores a saved clarification and sends its expected version', async () => {
  const mock = vi.fn(async (path: string, options: RequestInit) => ({ok: true, status: 200,
    json: async () => path.endsWith('/approvals') ? {items: []} : options.method === 'POST'
      ? {version: 3, messages: [{role: 'user', text: 'Reduced scope'}]}
      : {version: 2, messages: [{role: 'user', text: 'Existing clarification'}]}}));
  vi.stubGlobal('fetch', mock);
  render(<PendingWork runs={[{id: 'run-a', version: 1, state: 'CLARIFYING', message: 'Saved draft', execution_available: false}]}/>);
  fireEvent.click(screen.getByRole('button', {name: /Open conversation/}));
  expect(await screen.findByText('user: Existing clarification')).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText('Reply to clarification'), {target: {value: 'Reduced scope'}});
  fireEvent.click(screen.getByRole('button', {name: 'Save clarification'}));
  expect(await screen.findByRole('status')).toHaveTextContent('Clarification saved');
  const sent = mock.mock.calls.find(([, options]) => options.method === 'POST')!;
  expect(JSON.parse(sent[1].body as string).expected_version).toBe(2);
});
