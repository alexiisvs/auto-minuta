import { Button } from '@/components/ui/button'

import type { TranscriptionStatus } from '../types'

type RecorderControlsProps = {
  status: TranscriptionStatus | null
  pendingAction: 'start' | 'pause' | 'resume' | 'stop' | null
  onStart: () => void
  onPause: () => void
  onResume: () => void
  onStop: () => void
}

export const RecorderControls = ({
  status,
  pendingAction,
  onStart,
  onPause,
  onResume,
  onStop,
}: RecorderControlsProps) => {
  const busy = pendingAction !== null
  const isActive = status === 'recording' || status === 'paused'

  if (!isActive) {
    return (
      <Button variant="primary" onClick={onStart} isLoading={pendingAction === 'start'} disabled={busy}>
        <span className="size-2.5 rounded-full bg-white" aria-hidden />
        {status === 'stopped' ? 'Nueva grabación' : 'Grabar'}
      </Button>
    )
  }

  return (
    <div className="flex gap-2">
      {status === 'recording' ? (
        <Button onClick={onPause} isLoading={pendingAction === 'pause'} disabled={busy}>
          Pausar
        </Button>
      ) : (
        <Button onClick={onResume} isLoading={pendingAction === 'resume'} disabled={busy}>
          Reanudar
        </Button>
      )}
      <Button variant="accent" onClick={onStop} isLoading={pendingAction === 'stop'} disabled={busy}>
        Finalizar
      </Button>
    </div>
  )
}
