import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import App from './ThinPreview';

afterEach(() => vi.unstubAllGlobals());

it('clearly labels development data and never presents a scored verdict', () => {
  render(<App />);
  expect(screen.getByText(/Development profile only/)).toBeInTheDocument();
  expect(screen.getByText('80')).toBeInTheDocument();
  expect(screen.queryByRole('status')).not.toBeInTheDocument();
});

it('uses relative runtime API path and displays a truthful fixture result', async () => {
  const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ fixture: true,
    phase: 1, verdict: 'INSUFFICIENT_EVIDENCE', available_hours: 80,
    reason: 'Phase 1 transport fixture', request_id: 'request-fixture' }) });
  vi.stubGlobal('fetch', fetchMock);
  render(<App />);
  fireEvent.click(screen.getByRole('button', { name: /Test the thin path/ }));
  expect(await screen.findByRole('status')).toHaveTextContent('Insufficient evidence');
  expect(fetchMock.mock.calls[0][0]).toBe('/api/dev/roundtrip');
  expect(screen.getByText('request-fixture')).toBeInTheDocument();
});

it('shows a recoverable dependency error and re-enables the button', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ok: false, json: async () => ({message: 'Profile storage unavailable'})}));
  render(<App />);
  fireEvent.click(screen.getByRole('button', {name: /Test the thin path/}));
  expect(await screen.findByRole('alert')).toHaveTextContent('Profile storage unavailable');
  expect(screen.getByRole('button', {name: /Test the thin path/})).toBeEnabled();
});
