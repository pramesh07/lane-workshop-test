import { useCallback, useEffect, useState } from "react"

import { api, onAuthFailure } from "@/lib/api"
import type { AuthUser } from "@/types"

export type AuthStatus = "loading" | "authenticated" | "unauthenticated"

export function useAuth() {
  const [status, setStatus] = useState<AuthStatus>("loading")
  const [user, setUser] = useState<AuthUser | null>(null)

  const signOut = useCallback(() => {
    setUser(null)
    setStatus("unauthenticated")
  }, [])

  /** Restore the session from the refresh cookie on load. */
  useEffect(() => {
    let cancelled = false
    ;(async () => {
      try {
        if (!(await api.refresh())) throw new Error("no session")
        const me = await api.me()
        if (cancelled) return
        setUser(me)
        setStatus("authenticated")
      } catch {
        if (!cancelled) signOut()
      }
    })()
    return () => {
      cancelled = true
    }
  }, [signOut])

  /** The API client could not refresh an expired session. */
  useEffect(() => onAuthFailure(signOut), [signOut])

  const login = useCallback(async (email: string, password: string) => {
    await api.login(email, password)
    setUser(await api.me())
    setStatus("authenticated")
  }, [])

  const register = useCallback(async (email: string, password: string) => {
    await api.register(email, password)
    setUser(await api.me())
    setStatus("authenticated")
  }, [])

  /** The session stays signed in as the same user; only the tokens rotate. */
  const changePassword = useCallback(async (currentPassword: string, newPassword: string) => {
    await api.changePassword(currentPassword, newPassword)
  }, [])

  const logout = useCallback(async () => {
    try {
      await api.logout()
    } finally {
      signOut()
    }
  }, [signOut])

  return { status, user, login, register, changePassword, logout }
}
