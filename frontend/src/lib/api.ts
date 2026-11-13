import type {
  AuthUser,
  Task,
  TaskCreateInput,
  TaskStatus,
  TaskUpdateInput,
  TokenResponse,
} from "@/types"

const API_BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000"

/** Current access token — module memory only, never persisted to browser storage. */
let accessToken: string | null = null
/** In-flight refresh, shared by every caller that hits a 401 at the same time. */
let refreshInFlight: Promise<boolean> | null = null
const authFailureListeners = new Set<() => void>()

/** Subscribe to "session could not be refreshed"; returns an unsubscribe function. */
export function onAuthFailure(listener: () => void): () => void {
  authFailureListeners.add(listener)
  return () => {
    authFailureListeners.delete(listener)
  }
}

function clearSession() {
  accessToken = null
  authFailureListeners.forEach((listener) => listener())
}

const REGISTER_FALLBACK_MESSAGE = "Please check your email and password"
const CHANGE_PASSWORD_FALLBACK_MESSAGE = "Please check your new password"

async function errorFrom(res: Response): Promise<Error> {
  const body = await res.json().catch(() => null)
  return new Error(body?.detail ?? `Request failed with status ${res.status}`)
}

/** Calls to /api/auth/* carry the httpOnly refresh cookie. */
function authFetch(path: string, init?: RequestInit): Promise<Response> {
  return fetch(`${API_BASE_URL}/api/auth${path}`, {
    ...init,
    credentials: "include",
    headers: { "Content-Type": "application/json", ...init?.headers },
  })
}

async function storeTokens(res: Response): Promise<void> {
  const tokens = (await res.json()) as TokenResponse
  accessToken = tokens.access_token
}

function refreshAccessToken(): Promise<boolean> {
  refreshInFlight ??= (async () => {
    try {
      const res = await authFetch("/refresh", { method: "POST" })
      if (!res.ok) {
        accessToken = null
        return false
      }
      await storeTokens(res)
      return true
    } catch {
      accessToken = null
      return false
    } finally {
      refreshInFlight = null
    }
  })()
  return refreshInFlight
}

/** Bearer-authenticated fetch: on 401, refresh once and retry once. */
async function authedFetch(path: string, init?: RequestInit): Promise<Response> {
  const send = () =>
    fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
        ...init?.headers,
      },
    })

  const res = await send()
  if (res.status !== 401) return res

  if (!(await refreshAccessToken())) {
    clearSession()
    return res
  }
  const retried = await send()
  if (retried.status === 401) clearSession()
  return retried
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await authedFetch(path, init)

  if (!res.ok) {
    throw await errorFrom(res)
  }

  if (res.status === 204) {
    return undefined as T
  }

  return res.json() as Promise<T>
}

export const api = {
  login: async (email: string, password: string) => {
    const res = await authFetch("/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    })
    if (!res.ok) {
      throw await errorFrom(res)
    }
    await storeTokens(res)
  },

  /** Create an account and sign in; the access token is kept like login's. */
  register: async (email: string, password: string) => {
    let res: Response
    try {
      res = await authFetch("/register", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      })
    } catch {
      throw new Error(REGISTER_FALLBACK_MESSAGE)
    }
    if (!res.ok) {
      const body = await res.json().catch(() => null)
      // A string detail (e.g. the 409) is shown as-is; the 422 validation list never is.
      throw new Error(typeof body?.detail === "string" ? body.detail : REGISTER_FALLBACK_MESSAGE)
    }
    await storeTokens(res)
  },

  /** Revoke the refresh cookie server-side; the local token is dropped even if that fails. */
  logout: async () => {
    try {
      await authFetch("/logout", { method: "POST" })
    } finally {
      accessToken = null
    }
  },

  /** Change the signed-in user's password; the new access token replaces the current one. */
  changePassword: async (currentPassword: string, newPassword: string) => {
    let res: Response
    try {
      // Bearer-authenticated, with credentials so the rotated refresh cookie is stored.
      res = await authedFetch("/api/auth/change-password", {
        method: "POST",
        credentials: "include",
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
      })
    } catch {
      throw new Error(CHANGE_PASSWORD_FALLBACK_MESSAGE)
    }
    if (!res.ok) {
      const body = await res.json().catch(() => null)
      // A string detail (e.g. the 400) is shown as-is; the 422 validation list never is.
      throw new Error(
        typeof body?.detail === "string" ? body.detail : CHANGE_PASSWORD_FALLBACK_MESSAGE,
      )
    }
    await storeTokens(res)
  },

  /** Restore a session from the refresh cookie; resolves false when there is none. */
  refresh: () => refreshAccessToken(),

  me: () => request<AuthUser>("/api/auth/me"),

  listTasks: (query?: string) =>
    request<Task[]>(query ? `/api/tasks?${new URLSearchParams({ q: query })}` : "/api/tasks"),

  createTask: (input: TaskCreateInput) =>
    request<Task>("/api/tasks", {
      method: "POST",
      body: JSON.stringify(input),
    }),

  updateTask: (id: string, input: TaskUpdateInput) =>
    request<Task>(`/api/tasks/${id}`, {
      method: "PUT",
      body: JSON.stringify(input),
    }),

  moveTask: (id: string, status: TaskStatus, position: number) =>
    request<Task>(`/api/tasks/${id}/move`, {
      method: "PATCH",
      body: JSON.stringify({ status, position }),
    }),

  deleteTask: (id: string) =>
    request<void>(`/api/tasks/${id}`, { method: "DELETE" }),

  exportTasksCsv: async () => {
    const res = await authedFetch("/api/tasks/export")
    if (!res.ok) {
      throw await errorFrom(res)
    }
    return res.blob()
  },
}
