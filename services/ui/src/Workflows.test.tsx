import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import Workflows, { validWorkflow } from './Workflows';
import { Profile, rememberSession } from './api';

const profile: Profile = {user_id: 'alice', version: 1, skills: ['python'], interests: [],
  hours_per_week: 10, weeks_available: 4, team_size: 2, compute: 'laptop', goal: 'portfolio'};
const run = {id: 'a'.repeat(32), version: 3, state: 'WAITING_APPROVAL', mode: 'replay',
  notice: 'Synthetic test run', spent: {requests: 0, cost_usd: 0}, reserved: {requests: 0},
  caps: {requests: 0}, artifacts: {}, approval: {id: 'approval1', proposed_caps: {requests: 1}, expires_at: 9999999999}};
const close = vi.fn();
class Events { close = close; addEventListener = vi.fn(); }
afterEach(() => {vi.unstubAllGlobals(); vi.clearAllMocks(); rememberSession(null);});

it('shows approval before dispatch, sends expected version and closes streams on unmount', async () => {
  vi.stubGlobal('EventSource', Events);
  const fetch = vi.fn(async (url: string, options: RequestInit) => ({ok: true, status: 200,
    json: async () => url.endsWith('/workflows') ? {items: [run]} : options.method === 'POST' ? {...run, state: 'CANCELLED', version: 4} : run}));
  vi.stubGlobal('fetch', fetch);
  const view = render(<Workflows profile={profile} kind="history"/>);
  fireEvent.click(await screen.findByRole('button', {name: /WAITING_APPROVAL/}));
  expect(await screen.findByText('SYNTHETIC REPLAY · NO MODEL CALLS')).toBeInTheDocument();
  fireEvent.click(await screen.findByRole('button', {name: 'Decline and cancel'}));
  await waitFor(() => expect(fetch.mock.calls.some(([url]) => url.endsWith('/approval'))).toBe(true));
  const request = fetch.mock.calls.find(([url]) => url.endsWith('/approval'))![1];
  expect(JSON.parse(request.body as string)).toEqual({expected_version: 3, approval_id: 'approval1', decision: 'declined'});
  view.unmount(); expect(close).toHaveBeenCalled();
});

it('starts with the saved profile version and a bounded cap, not caller identity', async () => {
  vi.stubGlobal('EventSource', Events);
  const fetch = vi.fn(async (_url: string, options: RequestInit) => ({ok: true, status: 200,
    json: async () => options.method === 'POST' ? run : {items: []}}));
  vi.stubGlobal('fetch', fetch);
  render(<Workflows profile={profile} kind="validate" title="Deadline planner" description="Manual deadlines only"/>);
  fireEvent.change(screen.getByLabelText('Request cap'), {target: {value: '0'}});
  fireEvent.click(screen.getByRole('button', {name: 'Start validation'}));
  await screen.findByText('SYNTHETIC REPLAY · NO MODEL CALLS');
  const request = fetch.mock.calls.find(([,options]) => options.method === 'POST')![1];
  const body = JSON.parse(request.body as string);
  expect(body.profile_version).toBe(1); expect(body.caps.requests).toBe(0);
  expect(body.user_id).toBeUndefined();
});

it('rejects malformed run envelopes and reports service failures', async () => {
  expect(validWorkflow({...run, version: '3'})).toBe(false);
  expect(validWorkflow({...run, caps: null})).toBe(false);
  expect(validWorkflow({...run, artifacts: {results: [{candidate: null}]}})).toBe(false);
  vi.stubGlobal('fetch', vi.fn(async () => ({ok: false, status: 503, json: async () => ({message: 'Workflow service unavailable'})})));
  render(<Workflows profile={profile} kind="history"/>);
  expect(await screen.findByRole('alert')).toHaveTextContent('Workflow service unavailable');
});
