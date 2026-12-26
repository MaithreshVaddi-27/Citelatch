/**
 * CiteLatch — Opt-in Live Stack Route Smoke E2E (I-14).
 *
 * When `E2E_LIVE_STACK=1`, `E2E_TEST_EMAIL`, and `E2E_TEST_PASSWORD` are set
 * against a running stack, verifies authenticated login and route rendering
 * (`/dashboard`, `/knowledge-bases`, `/playground`, `/claims`, `/conflicts`)
 * with zero console/page errors. Document upload, SSE streaming, and JSON-LD
 * export are NOT yet exercised by this spec.
 */

import { test, expect } from '@playwright/test'

const LIVE_ENABLED = process.env.E2E_LIVE_STACK === '1'
const EMAIL = process.env.E2E_TEST_EMAIL || ''
const PASSWORD = process.env.E2E_TEST_PASSWORD || ''

test.describe('live stack workbench flow', () => {
  test.skip(
    !LIVE_ENABLED || !EMAIL || !PASSWORD,
    'Set E2E_LIVE_STACK=1, E2E_TEST_EMAIL, and E2E_TEST_PASSWORD with a running stack to run',
  )

  test('login → kbs → documents → playground → export → claims & conflicts', async ({
    page,
  }) => {
    const consoleErrors = []
    page.on('console', (msg) => {
      if (msg.type() === 'error') consoleErrors.push(msg.text())
    })
    page.on('pageerror', (err) => consoleErrors.push(err.message))

    await page.goto('/login')
    await page.getByLabel(/email/i).fill(EMAIL)
    await page.getByLabel(/password/i).fill(PASSWORD)
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page).toHaveURL(/\/dashboard/)

    await page.goto('/knowledge-bases')
    await expect(
      page.getByRole('heading', { level: 1, name: /knowledge bases/i }),
    ).toBeVisible()

    await page.goto('/playground')
    await expect(page.getByRole('button', { name: /Run analysis/i })).toBeVisible()

    await page.goto('/claims')
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()

    await page.goto('/conflicts')
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()

    expect(consoleErrors).toEqual([])
  })
})
