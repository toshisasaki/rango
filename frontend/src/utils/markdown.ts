function escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function formatInline(escaped: string): string {
  return escaped
    .replace(/`([^`]+)`/g, '<code class="px-1 py-0.5 rounded bg-slate-800 text-emerald-300 text-xs font-mono">$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong class="font-semibold text-slate-100">$1</strong>')
    .replace(/\*([^*]+)\*/g, '<em class="italic">$1</em>')
}

/**
 * Safely render basic recipe Markdown (headings, ordered/unordered lists, bold, italic, inline code).
 * All raw HTML is escaped first to prevent XSS.
 */
export function renderSafeMarkdown(markdown: string | null | undefined): string {
  if (!markdown || !markdown.trim()) return ''

  const lines = escapeHtml(markdown).split(/\r?\n/)
  const html: string[] = []
  let listType: 'ul' | 'ol' | null = null

  const closeList = () => {
    if (listType) {
      html.push(`</${listType}>`)
      listType = null
    }
  }

  for (const rawLine of lines) {
    const line = rawLine.trim()
    if (!line) {
      closeList()
      continue
    }

    const headingMatch = line.match(/^(#{1,3})\s+(.+)$/)
    if (headingMatch) {
      closeList()
      const level = headingMatch[1].length
      const cls =
        level === 1
          ? 'text-base font-bold text-slate-100 mt-3 mb-1'
          : 'text-sm font-bold text-emerald-300 mt-2.5 mb-1'
      html.push(`<h${level + 2} class="${cls}">${formatInline(headingMatch[2])}</h${level + 2}>`)
      continue
    }

    const olMatch = line.match(/^\d+\.\s+(.+)$/)
    if (olMatch) {
      if (listType !== 'ol') {
        closeList()
        html.push('<ol class="list-decimal list-inside space-y-1.5 text-sm text-slate-200 my-1.5">')
        listType = 'ol'
      }
      html.push(`<li>${formatInline(olMatch[1])}</li>`)
      continue
    }

    const ulMatch = line.match(/^[-*]\s+(.+)$/)
    if (ulMatch) {
      if (listType !== 'ul') {
        closeList()
        html.push('<ul class="list-disc list-inside space-y-1.5 text-sm text-slate-200 my-1.5">')
        listType = 'ul'
      }
      html.push(`<li>${formatInline(ulMatch[1])}</li>`)
      continue
    }

    closeList()
    html.push(`<p class="text-sm text-slate-200 leading-relaxed my-1.5">${formatInline(line)}</p>`)
  }

  closeList()
  return html.join('\n')
}
