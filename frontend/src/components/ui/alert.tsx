import type { ReactNode } from 'react'

export const Alert = ({ children, onDismiss }: { children: ReactNode; onDismiss?: () => void }) => (
  <div
    role="alert"
    className="flex items-start justify-between gap-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800"
  >
    <span>{children}</span>
    {onDismiss && (
      <button type="button" onClick={onDismiss} className="text-red-600 hover:text-red-800" aria-label="Cerrar">
        ✕
      </button>
    )}
  </div>
)
