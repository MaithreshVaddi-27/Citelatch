/**
 * Auth store — minimal global state for the current user session.
 *
 * The durable session credential is the httpOnly `citelatch_access` cookie
 * (set by the API on login; JS cannot read or steal it). The access JWT
 * returned by login is kept in MEMORY only — never localStorage — so an
 * XSS payload cannot exfiltrate a reusable token. After a reload the
 * session is restored from the cookie via GET /auth/me
 * (authService.restoreSession). Only the non-secret user profile is
 * cached in localStorage, for instant paint.
 */

import { useState, useCallback, useEffect } from 'react'

const TOKEN_KEY = 'citelatch_token' // legacy (pre-cookie) — purged on init
const USER_KEY  = 'citelatch_user'

/**
 * Decode a JWT payload without verifying its signature.
 * This is safe for client-side expiry checks — the server still validates
 * the signature on every API request.
 */
function decodeJwtPayload(token) {
  try {
    const base64Url = token.split('.')[1]
    if (!base64Url) return null
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(base64))
  } catch {
    return null
  }
}

/**
 * Return true if the token is absent or its `exp` claim has already passed.
 * Adds a 10-second buffer to account for clock skew.
 */
function isTokenExpired(token) {
  if (!token) return true
  const payload = decodeJwtPayload(token)
  // A token whose payload can't be decoded is not a valid session — treat it
  // as expired rather than letting `isAuthenticated` succeed on garbage. The
  // server still validates the signature; this only stops the UI from
  // rendering an authenticated shell for a token it cannot even read.
  if (!payload) return true
  // Backend access tokens always carry exp (app/security/security.py) — a
  // decodable token without one is not a session token we issued.
  if (!payload.exp) return true
  return Date.now() / 1000 > payload.exp - 10  // 10s skew buffer
}

/** Hydrate user from localStorage on startup. */
function loadUser() {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

// Module-level state + subscribers (lightweight pub/sub without React context re-renders)
let _user  = loadUser()
let _token = null // memory-only; the cookie is the durable credential

// Purge any pre-cookie persisted token from earlier app versions.
localStorage.removeItem(TOKEN_KEY)

const _subscribers = new Set()
let sessionVersion = 0
// Stay active until subscribers have been told, even after lazy expiry.
let sessionActive = false
// True after a cookie-backed /me restore succeeds (setSession sets it too:
// login also establishes the cookie server-side).
let _cookieSession = false
// True while a restoreSession() probe is in flight (route guards wait).
let _restoring = false

function notify(bumpVersion = true) {
  // sessionVersion rotation remounts SessionCache (and App under it), so
  // non-identity changes (restoring flips) must NOT bump it — doing so made
  // restoreSession remount-loop forever (observed live via Playwright).
  if (bumpVersion) sessionVersion++
  _subscribers.forEach((fn) => fn())
}

export const authStore = {
  getState: () => {
    // Lazily evict an expired in-memory token so any part of the app calling
    // getState() always sees a consistent, non-expired auth state. The
    // cookie session (if any) is server-owned expiry — a 401 clears it via
    // the httpClient interceptor.
    if (_token && isTokenExpired(_token)) {
      _token = null
    }
    return {
      user: _user,
      token: _token,
      isAuthenticated: !!_token || _cookieSession,
      sessionRestoring: _restoring,
      sessionVersion,
    }
  },

  setSession(token, user) {
    _token = token
    _user  = user
    _cookieSession = true
    sessionActive = true
    localStorage.setItem(USER_KEY, JSON.stringify(user))
    notify()
  },

  // Cookie-session restore succeeded (GET /auth/me): adopt the profile.
  setCookieSession(user) {
    _user  = user
    _cookieSession = true
    sessionActive = true
    localStorage.setItem(USER_KEY, JSON.stringify(user))
    notify()
  },

  setRestoring(restoring) {
    if (_restoring !== restoring) {
      _restoring = restoring
      notify(false) // no sessionVersion bump: rotation would remount App mid-restore
    }
  },

  clearSession() {
    _token = null
    _user  = null
    _cookieSession = false
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
    if (sessionActive) {
      sessionActive = false
      notify()
    }
  },

  subscribe(fn) {
    _subscribers.add(fn)
    return () => _subscribers.delete(fn)
  },
}

/**
 * React hook — subscribes to auth state changes.
 * Uses useEffect (not useState) for subscription lifecycle — fixes blank white page.
 */
export function useAuthStore() {
  const [state, setState] = useState(() => authStore.getState())

  const sync = useCallback(() => {
    setState(authStore.getState())
  }, [])

  useEffect(() => {
    // Subscribe on mount, unsubscribe on unmount
    const unsub = authStore.subscribe(sync)
    // Sync immediately in case state changed between render and effect
    sync()
    return unsub
  }, [sync])

  return state
}
