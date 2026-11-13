import { useSortable } from "@dnd-kit/sortable"
import { CSS } from "@dnd-kit/utilities"
import { Pencil, Trash2 } from "lucide-react"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader } from "@/components/ui/card"
import { cn, relativeTime } from "@/lib/utils"
import { STATUS_ACCENTS, type Task } from "@/types"

interface TaskCardProps {
  task: Task
  onEdit: () => void
  onDelete: () => void
  overlay?: boolean
}

export function TaskCard({ task, onEdit, onDelete, overlay }: TaskCardProps) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({
    id: task.id,
    data: { type: "Task", status: task.status },
  })

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
  }

  return (
    <Card
      ref={overlay ? undefined : setNodeRef}
      style={overlay ? undefined : style}
      {...(overlay ? {} : attributes)}
      {...(overlay ? {} : listeners)}
      className={cn(
        "group relative cursor-grab gap-2.5 overflow-hidden py-3 shadow-sm active:cursor-grabbing",
        "transition-[translate,scale,box-shadow,opacity] duration-150 ease-out",
        "hover:-translate-y-0.5 hover:shadow-md hover:ring-1 hover:ring-primary/20",
        isDragging && "opacity-40",
        overlay && "scale-[1.03] rotate-2 shadow-xl",
      )}
    >
      <span
        aria-hidden
        className={cn("absolute inset-y-0 left-0 w-1", STATUS_ACCENTS[task.status])}
      />

      <CardHeader className="pr-3 pl-4">
        <div className="flex items-start justify-between gap-2">
          <p className="text-sm font-medium leading-snug break-words">{task.title}</p>
          <div className="flex shrink-0 gap-1 opacity-100 transition-opacity sm:opacity-0 sm:group-hover:opacity-100 sm:group-focus-within:opacity-100">
            <Button
              variant="ghost"
              size="icon"
              className="h-6 w-6"
              onPointerDown={(e) => e.stopPropagation()}
              onClick={onEdit}
              aria-label="Edit task"
            >
              <Pencil className="size-3.5" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              className="h-6 w-6 text-destructive hover:text-destructive"
              onPointerDown={(e) => e.stopPropagation()}
              onClick={onDelete}
              aria-label="Delete task"
            >
              <Trash2 className="size-3.5" />
            </Button>
          </div>
        </div>
      </CardHeader>

      {task.description && (
        <CardContent className="pr-3 pl-4">
          <p className="text-muted-foreground line-clamp-3 text-xs break-words">
            {task.description}
          </p>
        </CardContent>
      )}

      <div className="pr-3 pl-4">
        <time
          dateTime={task.updated_at}
          title={new Date(task.updated_at).toLocaleString()}
          className="text-muted-foreground text-[11px]"
        >
          {relativeTime(task.updated_at)}
        </time>
      </div>
    </Card>
  )
}
