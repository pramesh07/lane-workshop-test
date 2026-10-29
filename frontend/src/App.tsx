import { useState } from "react"

import { Board } from "@/components/board"
import { LoginForm } from "@/components/login-form"
import { RegisterForm } from "@/components/register-form"
import { Toaster } from "@/components/ui/sonner"
import { useAuth } from "@/hooks/use-auth"

type AuthCredentialsHandler = (email: string, password: string) => Promise<void>

/** Unmounted once signed in, so every sign-out lands back on "Sign in". */
function SignedOutView({
  onLogin,
  onRegister,
}: {
  onLogin: AuthCredentialsHandler
  onRegister: AuthCredentialsHandler
}) {
  const [mode, setMode] = useState<"signin" | "register">("signin")

  return mode === "signin" ? (
    <LoginForm onLogin={onLogin} onSwitchToRegister={() => setMode("register")} />
  ) : (
    <RegisterForm onRegister={onRegister} onSwitchToSignIn={() => setMode("signin")} />
  )
}

function App() {
  const { status, user, login, register, changePassword, logout } = useAuth()

  return (
    <div className="flex h-svh flex-col">
      {status === "loading" && (
        <div className="text-muted-foreground flex flex-1 items-center justify-center text-sm">
          Loading…
        </div>
      )}
      {status === "unauthenticated" && <SignedOutView onLogin={login} onRegister={register} />}
      {status === "authenticated" && user && (
        <Board userEmail={user.email} onChangePassword={changePassword} onLogout={logout} />
      )}
      <Toaster />
    </div>
  )
}

export default App
