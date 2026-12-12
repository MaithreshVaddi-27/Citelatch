/**
 * Safe URL validation for model-generated markdown links and web evidence citations.
 * Blocks javascript:, data:, vbscript:, and other non-HTTP(S) schemes.
 */
export function isSafeHttpUrl(rawUrl, { allowRelative = false } = {}) {
  if (!rawUrl || typeof rawUrl !== 'string') return false
  const trimmed = rawUrl.trim()
  if (!trimmed) return false

  if (
    allowRelative &&
    (trimmed.startsWith('/') || trimmed.startsWith('#') || trimmed.startsWith('\\'))
  ) {
    // Reject protocol-relative forms: //evil.example, /\evil.example, \\evil.example
    // (browsers normalise backslashes to slashes).
    const second = trimmed[1]
    return second !== '/' && second !== '\\'
  }

  try {
    const parsed = new URL(trimmed)
    return parsed.protocol === 'http:' || parsed.protocol === 'https:'
  } catch {
    return false
  }
}
