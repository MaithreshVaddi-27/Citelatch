import { useCallback, useEffect, useRef, useState } from 'react'
import { copyToClipboard } from '@/lib/clipboard'

/**
 * useCopyFeedback — shared "Copied" feedback state for copy buttons.
 *
 * Replaces five hand-rolled copies (copied boolean / copiedId /
 * copiedIndex + setTimeout reset + unmount cleanup). Keyed by an arbitrary
 * id so list-row buttons track their own row; boolean sites pass a
 * constant key.
 *
 * @param {number} timeoutMs how long the copied state stays visible
 * @returns {{copiedKey: any, copy: (key: any, text: string) => Promise<boolean>, isCopied: (key: any) => boolean}}
 */
export function useCopyFeedback(timeoutMs = 1800) {
  const [copiedKey, setCopiedKey] = useState(null)
  const timerRef = useRef(null)

  const copy = useCallback(
    async (key, text) => {
      const ok = await copyToClipboard(text)
      if (!ok) return false
      if (timerRef.current) window.clearTimeout(timerRef.current)
      setCopiedKey(key)
      timerRef.current = window.setTimeout(() => setCopiedKey(null), timeoutMs)
      return true
    },
    [timeoutMs],
  )

  useEffect(
    () => () => {
      if (timerRef.current) window.clearTimeout(timerRef.current)
    },
    [],
  )

  const isCopied = useCallback((key) => copiedKey === key, [copiedKey])

  return { copiedKey, copy, isCopied }
}
