import { cn } from '@/utils/cn'

import type { TranscriptionStatus } from '../types'

const styles = {
  idle: { label: 'Listo para grabar', badge: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' },
  recording: { label: 'Grabando', badge: 'bg-red-50 text-red-700 ring-1 ring-red-200', dot: 'bg-red-600 animate-pulse' },
  paused: { label: 'En pausa', badge: 'bg-amber-50 text-amber-700 ring-1 ring-amber-200', dot: 'bg-amber-500' },
  stopped: { label: 'Finalizada', badge: 'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200', dot: 'bg-emerald-500' },
} as const

export const StatusBadge = ({ status }: { status: TranscriptionStatus | null }) => {
  const style = styles[status ?? 'idle']
  return (
    <span
      className={cn('inline-flex items-center gap-2 rounded-full px-3 py-1 text-sm font-medium', style.badge)}
      role="status"
    >
      <span className={cn('size-2.5 rounded-full', style.dot)} aria-hidden />
      {style.label}
    </span>
  )
}
