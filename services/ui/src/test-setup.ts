import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterEach } from 'vitest';

if (typeof globalThis.EventSource === 'undefined') {
  class MockEventSource {
    close() {}
    addEventListener() {}
    removeEventListener() {}
  }
  Object.defineProperty(globalThis, 'EventSource', {
    value: MockEventSource,
    writable: true,
    configurable: true,
  });
}

afterEach(cleanup);
