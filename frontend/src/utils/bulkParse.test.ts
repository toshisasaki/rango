import { describe, it, expect } from 'vitest'
import { parseFreezerLines, parsePantryLines } from './bulkParse'

describe('parsePantryLines', () => {
  const defaults = {
    category: 'Dry Goods & Pantry',
    status: 'in_stock' as const,
    defaultStore: 'Supermarket',
  }

  it('parses plain lines, inline category/status overrides, bullets, and deduplicates', () => {
    const input = `
      - Olive Oil
      Garlic, Produce, running_low
      * Milk | Dairy & Chilled | faltando
      Eggs, low
      olive oil
    `
    const parsed = parsePantryLines(input, defaults)
    expect(parsed).toEqual([
      {
        name: 'Olive Oil',
        category: 'Dry Goods & Pantry',
        status: 'in_stock',
        default_store: 'Supermarket',
      },
      {
        name: 'Garlic',
        category: 'Produce',
        status: 'running_low',
        default_store: 'Supermarket',
      },
      {
        name: 'Milk',
        category: 'Dairy & Chilled',
        status: 'out_of_stock',
        default_store: 'Supermarket',
      },
      {
        name: 'Eggs',
        category: 'Dry Goods & Pantry',
        status: 'running_low',
        default_store: 'Supermarket',
      },
    ])
  })
})

describe('parseFreezerLines', () => {
  it('parses plain names, xN / Nx multipliers, and comma-separated quantity + date', () => {
    const input = `
      - Beef Lasagna x4
      3x Chicken Broth
      Vegetable Soup, 2, 2026-12-01
      Black Beans
    `
    const parsed = parseFreezerLines(input, '2026-12-07')
    expect(parsed).toEqual([
      { name: 'Beef Lasagna', quantity: 4, date_frozen: '2026-12-07' },
      { name: 'Chicken Broth', quantity: 3, date_frozen: '2026-12-07' },
      { name: 'Vegetable Soup', quantity: 2, date_frozen: '2026-12-01' },
      { name: 'Black Beans', quantity: 1, date_frozen: '2026-12-07' },
    ])
  })
})
