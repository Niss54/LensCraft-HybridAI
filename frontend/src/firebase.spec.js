import { describe, expect, it } from 'vitest'

import { isHybridConfigured, parseQuickReadJson } from '@/firebase'

describe('firebase hybrid helper', () => {
  it('parses fenced and raw JSON quick-read responses', () => {
    const fenced = '```json\n{"impression":"Strong side light","techniques":["window_light"],"mood":"quiet"}\n```'
    expect(parseQuickReadJson(fenced)).toEqual({
      impression: 'Strong side light',
      techniques: ['window_light'],
      mood: 'quiet',
    })
    expect(parseQuickReadJson('not json at all')).toEqual({
      impression: '',
      techniques: [],
      mood: '',
    })
  })

  it('reports hybrid readiness from Firebase config cleanly', () => {
    expect(isHybridConfigured({})).toBe(false)
    expect(
      isHybridConfigured({
        VITE_FIREBASE_API_KEY: 'test-key',
        VITE_FIREBASE_PROJECT_ID: '',
        VITE_FIREBASE_APP_ID: '1:123:web:abc',
      }),
    ).toBe(false)
    expect(
      isHybridConfigured({
        VITE_FIREBASE_API_KEY: 'test-key',
        VITE_FIREBASE_PROJECT_ID: 'test-project',
        VITE_FIREBASE_APP_ID: '1:123:web:abc',
      }),
    ).toBe(true)
  })
})
