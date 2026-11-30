import { describe, it, expect } from 'vitest'
import { renderSafeMarkdown } from './markdown'

describe('renderSafeMarkdown', () => {
  it('renders headings, ordered lists, and inline emphasis', () => {
    const md = '# Sauce\n1. Chop **onions**\n2. Simmer *slowly*'
    const html = renderSafeMarkdown(md)
    expect(html).toContain('<h3')
    expect(html).toContain('<ol')
    expect(html).toContain('<strong')
    expect(html).toContain('<em')
  })

  it('escapes raw HTML to prevent XSS', () => {
    const html = renderSafeMarkdown('<script>alert("xss")</script>')
    expect(html).not.toContain('<script>')
    expect(html).toContain('&lt;script&gt;')
  })
})
