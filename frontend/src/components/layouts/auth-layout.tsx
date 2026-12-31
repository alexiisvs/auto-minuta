import type { ReactNode } from 'react'
import { Navigate } from 'react-router'

import { Brand } from '@/components/ui/brand'
import { useUser } from '@/lib/auth'

/** Páginas de login y registro: quien ya tiene sesión pasa directo a la app. */
export const AuthLayout = ({ title, children }: { title: string; children: ReactNode }) => {
  const user = useUser()
  if (user.data) return <Navigate to="/" replace />

  return (
    <main className="flex min-h-full flex-col items-center gap-6 bg-slate-50 px-6 py-16 text-slate-900">
      <Brand />
      <div className="flex w-full max-w-sm flex-col gap-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-lg font-semibold">{title}</h1>
        {children}
      </div>
    </main>
  )
}
