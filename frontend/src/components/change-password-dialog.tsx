import { useRef, useState, type FormEvent } from "react"
import { toast } from "sonner"

import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"

const PASSWORD_MIN_LENGTH = 8

interface ChangePasswordDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onChangePassword: (currentPassword: string, newPassword: string) => Promise<void>
}

export function ChangePasswordDialog({
  open,
  onOpenChange,
  onChangePassword,
}: ChangePasswordDialogProps) {
  const [currentPassword, setCurrentPassword] = useState("")
  const [newPassword, setNewPassword] = useState("")
  const [confirmPassword, setConfirmPassword] = useState("")
  const [submitting, setSubmitting] = useState(false)
  // Set synchronously, so a second click before the re-render can't send a second request.
  const inFlight = useRef(false)

  function clearFields() {
    setCurrentPassword("")
    setNewPassword("")
    setConfirmPassword("")
  }

  /** Cancel, the close button, Escape and the overlay all land here; ignored mid-request. */
  function handleOpenChange(nextOpen: boolean) {
    if (submitting) return
    if (!nextOpen) clearFields()
    onOpenChange(nextOpen)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    // Checked here, not with minLength, so the error is a toast and no request is sent.
    if (newPassword !== confirmPassword) {
      toast.error("Passwords do not match")
      return
    }
    if (newPassword.length < PASSWORD_MIN_LENGTH) {
      toast.error(`Password must be at least ${PASSWORD_MIN_LENGTH} characters`)
      return
    }
    if (newPassword === currentPassword) {
      toast.error("New password must be different from the current password")
      return
    }
    if (inFlight.current) return
    inFlight.current = true
    setSubmitting(true)
    try {
      // The confirm value stays in the form; only current and new are sent.
      await onChangePassword(currentPassword, newPassword)
      toast.success("Password changed")
      clearFields()
      onOpenChange(false)
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Password change failed")
    } finally {
      inFlight.current = false
      setSubmitting(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent className="sm:max-w-md">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>Change password</DialogTitle>
            <DialogDescription>Enter your current password and choose a new one.</DialogDescription>
          </DialogHeader>

          <div className="grid gap-4 py-4">
            <div className="grid gap-2">
              <Label htmlFor="change-password-current">Current password</Label>
              <Input
                id="change-password-current"
                type="password"
                autoComplete="current-password"
                value={currentPassword}
                disabled={submitting}
                onChange={(e) => setCurrentPassword(e.target.value)}
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="change-password-new">New password</Label>
              <Input
                id="change-password-new"
                type="password"
                autoComplete="new-password"
                value={newPassword}
                disabled={submitting}
                onChange={(e) => setNewPassword(e.target.value)}
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="change-password-confirm">Confirm new password</Label>
              <Input
                id="change-password-confirm"
                type="password"
                autoComplete="new-password"
                value={confirmPassword}
                disabled={submitting}
                onChange={(e) => setConfirmPassword(e.target.value)}
              />
            </div>
          </div>

          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              disabled={submitting}
              onClick={() => handleOpenChange(false)}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={submitting}>
              Change password
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
