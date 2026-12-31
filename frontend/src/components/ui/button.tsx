import type { ButtonHTMLAttributes } from 'react'

import { cn } from '@/utils/cn'

const variants = {
  primary: 'bg-red-600 text-white hover:bg-red-700 focus-visible:outline-red-600',
  secondary: 'bg-white text-indigo-700 ring-1 ring-indigo-200 hover:bg-indigo-50 focus-visible:outline-indigo-600',
  accent: 'bg-indigo-600 text-white hover:bg-indigo-700 focus-visible:outline-indigo-600',
} as const

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: keyof typeof variants
  isLoading?: boolean
}

export const Button = ({
  variant = 'secondary',
  isLoading = false,
  disabled,
  className,
  children,
  ...props
}: ButtonProps) => (
  <button
    type="button"
    disabled={disabled || isLoading}
    className={cn(
      'inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium shadow-sm transition-colors',
      'focus-visible:outline-2 focus-visible:outline-offset-2 disabled:cursor-not-allowed disabled:opacity-50',
      variants[variant],
      className,
    )}
    {...props}
  >
    {isLoading && (
      <span className="size-4 animate-spin rounded-full border-2 border-current border-t-transparent" aria-hidden />
    )}
    {children}
  </button>
)
