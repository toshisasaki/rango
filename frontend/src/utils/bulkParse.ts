import type { FreezerItemTransfer, PantryItemTransfer } from '@/api/types'

export type PantryStatus = 'in_stock' | 'running_low' | 'out_of_stock'

const STATUS_ALIASES: Record<string, PantryStatus> = {
  in_stock: 'in_stock',
  'in stock': 'in_stock',
  in: 'in_stock',
  ok: 'in_stock',
  'em estoque': 'in_stock',
  running_low: 'running_low',
  'running low': 'running_low',
  low: 'running_low',
  acabando: 'running_low',
  baixo: 'running_low',
  out_of_stock: 'out_of_stock',
  'out of stock': 'out_of_stock',
  out: 'out_of_stock',
  empty: 'out_of_stock',
  faltando: 'out_of_stock',
  'sem estoque': 'out_of_stock',
}

function stripBullet(line: string): string {
  return line.replace(/^\s*[-*•]\s+/, '').trim()
}

function parseStatusToken(raw: string | undefined): PantryStatus | null {
  if (!raw) return null
  return STATUS_ALIASES[raw.trim().toLowerCase()] ?? null
}

export interface PantryDefaults {
  category: string
  status: PantryStatus
  defaultStore?: string | null
}

export function parsePantryLines(text: string, defaults: PantryDefaults): PantryItemTransfer[] {
  const results: PantryItemTransfer[] = []
  const seen = new Set<string>()

  for (const rawLine of text.split(/\r?\n/)) {
    const cleaned = stripBullet(rawLine)
    if (!cleaned) continue

    const parts = cleaned
      .split(/[,;|]/)
      .map((p) => p.trim())
      .filter((p) => p.length > 0)

    const name = parts[0]
    if (!name) continue

    const key = name.toLowerCase()
    if (seen.has(key)) continue
    seen.add(key)

    let category = defaults.category
    let status: PantryStatus = defaults.status

    if (parts.length === 2) {
      const maybeStatus = parseStatusToken(parts[1])
      if (maybeStatus) {
        status = maybeStatus
      } else {
        category = parts[1]
      }
    } else if (parts.length >= 3) {
      category = parts[1]
      status = parseStatusToken(parts[2]) ?? defaults.status
    }

    results.push({
      name,
      category,
      status,
      default_store: defaults.defaultStore || null,
    })
  }

  return results
}

const ISO_DATE_RE = /^\d{4}-\d{2}-\d{2}$/

export function parseFreezerLines(text: string, defaultDate: string): FreezerItemTransfer[] {
  const results: FreezerItemTransfer[] = []

  for (const rawLine of text.split(/\r?\n/)) {
    const cleaned = stripBullet(rawLine)
    if (!cleaned) continue

    let name = cleaned
    let quantity = 1
    let dateFrozen = defaultDate

    if (/[,;|]/.test(cleaned)) {
      const parts = cleaned
        .split(/[,;|]/)
        .map((p) => p.trim())
        .filter((p) => p.length > 0)

      name = parts[0] || ''
      for (const token of parts.slice(1)) {
        if (ISO_DATE_RE.test(token)) {
          dateFrozen = token
        } else {
          const num = Number.parseInt(token.replace(/^[x×]|[x×]$/gi, ''), 10)
          if (Number.isFinite(num) && num >= 1) {
            quantity = num
          }
        }
      }
    } else {
      // Support "Lasagna x4" / "Lasagna ×4" or "4x Lasagna"
      const suffixMatch = cleaned.match(/^(.+?)\s*[x×]\s*(\d+)$/i)
      const prefixMatch = cleaned.match(/^(\d+)\s*[x×]\s+(.+)$/i)
      if (suffixMatch) {
        name = suffixMatch[1].trim()
        quantity = Math.max(1, Number.parseInt(suffixMatch[2], 10))
      } else if (prefixMatch) {
        quantity = Math.max(1, Number.parseInt(prefixMatch[1], 10))
        name = prefixMatch[2].trim()
      }
    }

    if (!name) continue
    results.push({
      name,
      quantity,
      date_frozen: dateFrozen,
    })
  }

  return results
}
