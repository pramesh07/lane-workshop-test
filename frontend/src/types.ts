export const TASK_STATUSES = ["todo", "in_progress", "in_review", "done"] as const

export type TaskStatus = (typeof TASK_STATUSES)[number]

export interface Task {
  id: string
  title: string
  description: string | null
  status: TaskStatus
  position: number
  created_at: string
  updated_at: string
}

export interface TaskCreateInput {
  title: string
  description?: string | null
  status?: TaskStatus
}

export interface TaskUpdateInput {
  title?: string
  description?: string | null
  status?: TaskStatus
  position?: number
}

export const STATUS_LABELS: Record<TaskStatus, string> = {
  todo: "To Do",
  in_progress: "In Progress",
  in_review: "In Review",
  done: "Done",
}

/** Accent colour per status — shared by the column header dot and the task card stripe. */
export const STATUS_ACCENTS: Record<TaskStatus, string> = {
  todo: "bg-slate-400",
  in_progress: "bg-blue-500",
  in_review: "bg-amber-500",
  done: "bg-emerald-500",
}

/** Soft column surface tint per status — keeps the four columns distinguishable at a glance. */
export const STATUS_TINTS: Record<TaskStatus, string> = {
  todo: "bg-slate-500/5",
  in_progress: "bg-blue-500/5",
  in_review: "bg-amber-500/5",
  done: "bg-emerald-500/5",
}

export interface AuthUser {
  id: string
  email: string
}

export interface TokenResponse {
  access_token: string
  token_type: "bearer"
  expires_in: number
}
