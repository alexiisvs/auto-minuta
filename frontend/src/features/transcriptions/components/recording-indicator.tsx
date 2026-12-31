import { cn } from '@/utils/cn'

import { useTranscriptions } from '../api/get-transcriptions'

/** Punto que avisa, desde cualquier vista, que hay una grabación en curso. */
export const RecordingIndicator = () => {
  const history = useTranscriptions()
  const active = history.data?.find((t) => t.status !== 'stopped')
  if (!active) return null

  const isPaused = active.status === 'paused'
  return (
    <span className={cn('ml-auto size-2.5 rounded-full', isPaused ? 'bg-amber-500' : 'animate-pulse bg-red-600')}>
      <span className="sr-only">{isPaused ? '(en pausa)' : '(grabando)'}</span>
    </span>
  )
}
