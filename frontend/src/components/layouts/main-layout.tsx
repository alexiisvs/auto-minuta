import type { ReactNode } from 'react'
import { NavLink } from 'react-router'

import { Brand } from '@/components/ui/brand'
import { LogoutIcon } from '@/components/ui/icons'
import { useLogout, useUser } from '@/lib/auth'
import { cn } from '@/utils/cn'

const itemStyles =
  'flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-indigo-600'
const inactiveStyles = 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'

export type NavigationItem = {
  to: string
  label: string
  icon: ReactNode
  indicator?: ReactNode
}

const UserMenu = () => {
  const user = useUser()
  const logout = useLogout()
  if (!user.data) return null

  return (
    <div className="border-t border-slate-200 p-3">
      <p className="truncate px-3 py-2 text-sm font-medium text-slate-900">{user.data.username}</p>
      <button
        type="button"
        disabled={logout.isPending}
        onClick={() => logout.mutate()}
        className={cn(itemStyles, inactiveStyles, 'disabled:opacity-50')}
      >
        <LogoutIcon />
        Cerrar sesión
      </button>
    </div>
  )
}

type MainLayoutProps = {
  navigation: NavigationItem[]
  children: ReactNode
}

/** Navbar lateral fijo y, al lado, la vista seleccionada. */
export const MainLayout = ({ navigation, children }: MainLayoutProps) => (
  <div className="flex h-full bg-slate-50 text-slate-900">
    <aside className="flex w-60 shrink-0 flex-col border-r border-slate-200 bg-white">
      <div className="px-5 py-5">
        <Brand />
      </div>
      <nav aria-label="Principal" className="flex flex-1 flex-col gap-1 overflow-y-auto p-3">
        {navigation.map(({ to, label, icon, indicator }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(itemStyles, isActive ? 'bg-indigo-50 text-indigo-700' : inactiveStyles)
            }
          >
            {icon}
            {label}
            {indicator}
          </NavLink>
        ))}
      </nav>
      <UserMenu />
    </aside>
    <main className="relative min-w-0 flex-1">{children}</main>
  </div>
)

/** Contenido de una vista. Oculta conserva su estado y su scroll, pero no se ve ni recibe el foco.
 * El margen inferior es un after: con padding se perdería cuando el contenido supera el alto. */
export const Page = ({ isHidden = false, children }: { isHidden?: boolean; children: ReactNode }) => (
  <div className={cn('absolute inset-0 overflow-y-auto', isHidden && 'invisible')}>
    <div className="mx-auto flex h-full max-w-4xl flex-col gap-4 px-8 pt-8 after:h-4 after:shrink-0">{children}</div>
  </div>
)
