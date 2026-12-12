/**
 * Auth service — API calls for the FastAPI /api/v1/auth/* routes.
 */

import api from '@/lib/httpClient'
import { authStore } from '@/store/authStore'

let restoreInFlight = null

export const authService = {
  async login(email, password) {
    const { data } = await api.post('/api/v1/auth/login', { email, password })
    authStore.setSession(data.access_token, data.user)
    return data
  },

  // Restore a cookie session after reload (the access JWT is memory-only).
  // Sets sessionRestoring so route guards wait instead of bouncing to
  // /login. A 401/network failure simply leaves the app unauthenticated.
  // Concurrent calls share one in-flight probe (remounts must not refire).
  async restoreSession() {
    if (authStore.getState().isAuthenticated) return authStore.getState().user
    if (restoreInFlight) return restoreInFlight
    authStore.setRestoring(true)
    restoreInFlight = (async () => {
      try {
        const { data } = await api.get('/api/v1/auth/me')
        authStore.setCookieSession(data)
        return data
      } catch {
        return null
      } finally {
        authStore.setRestoring(false)
        restoreInFlight = null
      }
    })()
    return restoreInFlight
  },

  async register(email, password, fullName) {
    const { data } = await api.post('/api/v1/auth/register', {
      email,
      password,
      full_name: fullName,
    })
    return data
  },

  async logout() {
    const { sessionVersion } = authStore.getState()
    // P0-SEC FIX (2026-09-06 audit): previously only cleared local state,
    // leaving the JWT valid server-side until expiry (SEC-H1 bypass).
    // Now revokes via POST /auth/logout so the denylist blocks reuse.
    try {
      await api.post('/api/v1/auth/logout')
    } catch {
      // ignore — still clear local session even if revoke fails/offline
    } finally {
      if (authStore.getState().sessionVersion === sessionVersion) {
        authStore.clearSession()
      }
    }
  },
}
