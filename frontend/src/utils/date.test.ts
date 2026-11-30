import { describe, it, expect } from 'vitest'
import { addDays, formatLocalDate, getMonday } from './date'

describe('date utilities', () => {
  it('formats local calendar dates without UTC shift', () => {
    const lateEvening = new Date(2026, 6, 27, 23, 55, 0) // Jul 27, 2026 23:55 local
    expect(formatLocalDate(lateEvening)).toBe('2026-07-27')

    const earlyMorning = new Date(2026, 0, 5, 0, 5, 0) // Jan 5, 2026 00:05 local
    expect(formatLocalDate(earlyMorning)).toBe('2026-01-05')
  })

  it('computes Monday for mid-week and Sunday dates', () => {
    // 2026-07-29 is Wednesday
    expect(formatLocalDate(getMonday(new Date(2026, 6, 29)))).toBe('2026-07-27')
    // 2026-08-02 is Sunday -> Monday should be 2026-07-27
    expect(formatLocalDate(getMonday(new Date(2026, 7, 2)))).toBe('2026-07-27')
  })

  it('adds days cleanly across month boundaries', () => {
    const start = new Date(2026, 6, 27)
    expect(formatLocalDate(addDays(start, 6))).toBe('2026-08-02')
    expect(formatLocalDate(addDays(start, -7))).toBe('2026-07-20')
  })
})
