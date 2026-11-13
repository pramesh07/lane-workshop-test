import { useMemo, useState } from "react"
import {
  DndContext,
  DragOverlay,
  PointerSensor,
  closestCorners,
  useSensor,
  useSensors,
  type DragCancelEvent,
  type DragEndEvent,
  type DragOverEvent,
  type DragStartEvent,
} from "@dnd-kit/core"
import { Download, KeyRound, LogOut, Plus, RefreshCw } from "lucide-react"

import { Button } from "@/components/ui/button"
import { ChangePasswordDialog } from "@/components/change-password-dialog"
import { Column } from "@/components/column"
import { DeleteTaskDialog } from "@/components/delete-task-dialog"
import { TaskCard } from "@/components/task-card"
import { TaskSearch } from "@/components/task-search"
import { TaskDialog } from "@/components/task-dialog"
import { useTasks } from "@/hooks/use-tasks"
import { api } from "@/lib/api"
import { TASK_STATUSES, type Task, type TaskStatus } from "@/types"

function todayStamp() {
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, "0")
  const day = String(now.getDate()).padStart(2, "0")
  return `${year}-${month}-${day}`
}

interface BoardProps {
  userEmail: string
  onChangePassword: (currentPassword: string, newPassword: string) => Promise<void>
  onLogout: () => void
}

export function Board({ userEmail, onChangePassword, onLogout }: BoardProps) {
  const {
    tasks,
    loading,
    error,
    search,
    setSearch,
    searching,
    createTask,
    updateTask,
    deleteTask,
    reorderLocal,
    persistMove,
    reload,
  } = useTasks()

  const [activeTask, setActiveTask] = useState<Task | null>(null)
  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingTask, setEditingTask] = useState<Task | null>(null)
  const [dialogDefaultStatus, setDialogDefaultStatus] = useState<TaskStatus>("todo")
  const [deletingTask, setDeletingTask] = useState<Task | null>(null)
  const [changePasswordOpen, setChangePasswordOpen] = useState(false)

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
  )

  const tasksByStatus = useMemo(() => {
    const grouped = Object.fromEntries(TASK_STATUSES.map((s) => [s, [] as Task[]])) as Record<
      TaskStatus,
      Task[]
    >
    for (const task of tasks) {
      grouped[task.status].push(task)
    }
    for (const status of TASK_STATUSES) {
      grouped[status].sort((a, b) => a.position - b.position)
    }
    return grouped
  }, [tasks])

  function openCreateDialog(status: TaskStatus) {
    setEditingTask(null)
    setDialogDefaultStatus(status)
    setDialogOpen(true)
  }

  function openEditDialog(task: Task) {
    setEditingTask(task)
    setDialogDefaultStatus(task.status)
    setDialogOpen(true)
  }

  async function handleDialogSubmit(values: {
    title: string
    description: string
    status: TaskStatus
  }) {
    if (editingTask) {
      await updateTask(editingTask.id, {
        title: values.title,
        description: values.description || null,
        status: values.status,
      })
    } else {
      await createTask({
        title: values.title,
        description: values.description || null,
        status: values.status,
      })
    }
  }

  function handleDragStart(event: DragStartEvent) {
    const task = tasks.find((t) => t.id === event.active.id)
    setActiveTask(task ?? null)
  }

  function handleDragOver(event: DragOverEvent) {
    const { active, over } = event
    if (!over) return

    const activeId = active.id as string
    const overId = over.id as string
    if (activeId === overId) return

    const activeTaskItem = tasks.find((t) => t.id === activeId)
    if (!activeTaskItem) return

    const overIsColumn = over.data.current?.type === "Column"
    const overStatus: TaskStatus = overIsColumn
      ? (overId as TaskStatus)
      : (tasks.find((t) => t.id === overId)?.status ?? activeTaskItem.status)

    const destColumnTasks = tasksByStatus[overStatus]

    if (overIsColumn) {
      if (activeTaskItem.status !== overStatus) {
        reorderLocal(activeId, overStatus, destColumnTasks.length)
      }
      return
    }

    const overIndex = destColumnTasks.findIndex((t) => t.id === overId)
    if (overIndex === -1) return

    const currentIndex = destColumnTasks.findIndex((t) => t.id === activeId)
    if (activeTaskItem.status === overStatus && currentIndex === overIndex) return

    reorderLocal(activeId, overStatus, overIndex)
  }

  function handleDragEnd(event: DragEndEvent) {
    setActiveTask(null)
    const { active, over } = event
    if (!over) {
      reload()
      return
    }

    const activeId = active.id as string
    const task = tasks.find((t) => t.id === activeId)
    if (!task) return

    const columnTasks = tasksByStatus[task.status]
    const index = columnTasks.findIndex((t) => t.id === activeId)
    if (index === -1) return

    const prevTask = columnTasks[index - 1]
    const nextTask = columnTasks[index + 1]

    let position: number
    if (!prevTask && !nextTask) position = 1
    else if (!prevTask) position = nextTask.position - 1
    else if (!nextTask) position = prevTask.position + 1
    else position = (prevTask.position + nextTask.position) / 2

    if (position !== task.position) {
      persistMove(activeId, task.status, position)
    }
  }

  function handleDragCancel(_event: DragCancelEvent) {
    setActiveTask(null)
    reload()
  }

  async function handleExportCsv() {
    const blob = await api.exportTasksCsv()
    const url = URL.createObjectURL(blob)
    const link = document.createElement("a")
    link.href = url
    link.download = `tasks-${todayStamp()}.csv`
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
  }

  if (error) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-3 p-8 text-center">
        <p className="text-destructive text-sm">{error}</p>
        <Button variant="outline" onClick={reload}>
          <RefreshCw className="size-4" /> Retry
        </Button>
      </div>
    )
  }

  return (
    <div className="flex flex-1 flex-col overflow-hidden">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b px-4 py-3 sm:px-6">
        <div>
          <h1 className="text-lg font-semibold">TODO Board</h1>
          <p className="text-muted-foreground text-xs">
            {tasks.length} task{tasks.length === 1 ? "" : "s"}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <TaskSearch value={search} onChange={setSearch} />
          <span className="text-muted-foreground hidden text-xs sm:inline">{userEmail}</span>
          <Button variant="outline" onClick={handleExportCsv}>
            <Download className="size-4" /> Export CSV
          </Button>
          <Button onClick={() => openCreateDialog("todo")}>
            <Plus className="size-4" /> New task
          </Button>
          <div className="flex items-center gap-1 border-l pl-2">
            <Button variant="ghost" onClick={() => setChangePasswordOpen(true)}>
              <KeyRound className="size-4" /> Change password
            </Button>
            <Button variant="ghost" onClick={onLogout}>
              <LogOut className="size-4" /> Log out
            </Button>
          </div>
        </div>
      </header>

      <div className="flex-1 overflow-x-auto overflow-y-hidden px-4 py-4 sm:px-6">
        {loading ? (
          <div
            role="status"
            aria-label="Loading tasks"
            className="flex h-full items-start gap-4"
          >
            {TASK_STATUSES.map((status) => (
              <div
                key={status}
                className="bg-muted/40 flex w-72 shrink-0 animate-pulse flex-col gap-2 rounded-xl p-3 sm:w-80"
              >
                <div className="bg-muted h-4 w-24 rounded" />
                <div className="bg-muted h-16 rounded-lg" />
                <div className="bg-muted h-16 rounded-lg" />
              </div>
            ))}
          </div>
        ) : (
          <DndContext
            sensors={sensors}
            collisionDetection={closestCorners}
            onDragStart={handleDragStart}
            onDragOver={handleDragOver}
            onDragEnd={handleDragEnd}
            onDragCancel={handleDragCancel}
          >
            {searching && tasks.length === 0 && (
              <p role="status" className="text-muted-foreground pb-3 text-sm">
                No tasks match your search
              </p>
            )}
            <div className="flex h-full items-start gap-4">
              {TASK_STATUSES.map((status) => (
                <Column
                  key={status}
                  status={status}
                  tasks={tasksByStatus[status]}
                  onAddTask={() => openCreateDialog(status)}
                  onEditTask={openEditDialog}
                  onDeleteTask={setDeletingTask}
                />
              ))}
            </div>

            <DragOverlay>
              {activeTask && (
                <TaskCard task={activeTask} onEdit={() => {}} onDelete={() => {}} overlay />
              )}
            </DragOverlay>
          </DndContext>
        )}
      </div>

      <TaskDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        task={editingTask}
        defaultStatus={dialogDefaultStatus}
        onSubmit={handleDialogSubmit}
      />

      <DeleteTaskDialog
        task={deletingTask}
        onOpenChange={(open) => !open && setDeletingTask(null)}
        onConfirm={() => {
          if (deletingTask) deleteTask(deletingTask.id)
          setDeletingTask(null)
        }}
      />

      <ChangePasswordDialog
        open={changePasswordOpen}
        onOpenChange={setChangePasswordOpen}
        onChangePassword={onChangePassword}
      />
    </div>
  )
}
