import type { ReactNode } from 'react'
import { Navigate } from 'react-router'

import { Alert } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { useUser } from '@/lib/auth'

/** Solo muestra la página si hay sesión. Es comodidad: quien protege los datos es el backend. */
export const ProtectedRoute = ({ children }: { children: ReactNode }) => {
  const user = useUser()

  if (user.data) return children
  if (user.data === null) return <Navigate to="/login" replace />
  if (!user.isError) return null

  return (
    <main className="mx-auto flex max-w-md flex-col gap-4 px-6 py-16">
      <Alert>{user.error.message}</Alert>
      <Button className="self-start" isLoading={user.isFetching} onClick={() => user.refetch()}>
        Reintentar
      </Button>
    </main>
  )
}
