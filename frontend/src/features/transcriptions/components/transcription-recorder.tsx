import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState, type ReactNode } from 'react'

import { Alert } from '@/components/ui/alert'

import { useAppConfig } from '../api/get-app-config'
import { useTranscriptions } from '../api/get-transcriptions'
import { useCreateTranscription } from '../api/create-transcription'
import { usePauseTranscription } from '../api/pause-transcription'
import { useResumeTranscription } from '../api/resume-transcription'
import { useStopTranscription } from '../api/stop-transcription'
import { useBrowserAudio } from '../hooks/use-browser-audio'
import { useTranscriptStream } from '../hooks/use-transcript-stream'
import type { Transcription, TranscriptionStatus } from '../types'

import { DownloadButton } from './download-button'
import { RecorderControls } from './recorder-controls'
import { StatusBadge } from './status-badge'
import { TranscriptPanel } from './transcript-panel'

type Current = { id: string; title: string; status: TranscriptionStatus }

type TranscriptionRecorderProps = {
  /** Resumen, que es de otra feature. Aparece al finalizar, si hay texto que resumir. */
  renderSummary: (transcriptionId: string) => ReactNode
}

export const TranscriptionRecorder = ({ renderSummary }: TranscriptionRecorderProps) => {
  const queryClient = useQueryClient()
  const [current, setCurrent] = useState<Current | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const config = useAppConfig()
  const history = useTranscriptions()

  // Si se recarga la página durante una grabación, se retoma la que sigue activa.
  const resumable = history.data?.find((t) => t.status !== 'stopped')
  if (!current && resumable) {
    setCurrent({ id: resumable.id, title: resumable.title, status: resumable.status })
  }
  const stream = useTranscriptStream(current?.id ?? null)

  const mutationConfig = {
    onSuccess: (transcription: Transcription) => {
      setActionError(null)
      setCurrent({ id: transcription.id, title: transcription.title, status: transcription.status })
    },
    onError: (error: Error) => setActionError(error.message),
  }
  const create = useCreateTranscription({ mutationConfig })
  const pause = usePauseTranscription({ mutationConfig })
  const resume = useResumeTranscription({ mutationConfig })
  const stop = useStopTranscription({ mutationConfig })

  // El WebSocket tiene el estado más reciente (p. ej. si la grabación se cortó por un error).
  const status = stream.status ?? current?.status ?? null
  // El historial y el punto del navbar siguen ese estado, aunque no lo haya cambiado un botón.
  useEffect(() => {
    if (stream.status) void queryClient.invalidateQueries({ queryKey: ['transcriptions'] })
  }, [stream.status, queryClient])
  const pendingAction = create.isPending
    ? 'start'
    : pause.isPending
      ? 'pause'
      : resume.isPending
        ? 'resume'
        : stop.isPending
          ? 'stop'
          : null
  const error = actionError ?? stream.error ?? (config.isError ? config.error.message : null)

  // Modo browser: el navegador captura el audio mientras la grabación está activa. En pausa
  // la captura sigue abierta pero no se envía nada; al finalizar se libera.
  const isBrowserMode = config.data?.audio_capture_mode === 'browser'
  const audio = useBrowserAudio()
  const { stop: stopCapture, disconnect: stopSending } = audio

  useEffect(() => {
    if (status === 'paused') stopSending()
    else if (status !== 'recording') stopCapture()
  }, [status, stopCapture, stopSending])

  // Grabando sin captura (se recargó la página o se dejó de compartir): se pausa, y al
  // reanudar se vuelve a pedir el audio. Una sola vez: si la pausa falla, no se reintenta.
  const lostCapture = isBrowserMode && status === 'recording' && !audio.isCapturing
  const pausedForLostCapture = useRef(false)
  const currentId = current?.id
  const { mutate: pauseRecording } = pause
  useEffect(() => {
    if (!lostCapture) {
      pausedForLostCapture.current = false
      return
    }
    if (pausedForLostCapture.current || !currentId || pendingAction !== null) return
    pausedForLostCapture.current = true
    pauseRecording(currentId)
  }, [lostCapture, currentId, pendingAction, pauseRecording])

  /** Si no hay captura, pide el audio antes de llamar al backend: el diálogo de Chrome
   * necesita el clic. Al reanudar una pausa la captura sigue abierta y no se pregunta. */
  const withCapture = async (action: () => Promise<Transcription>) => {
    setActionError(null)
    if (!audio.isCapturing) {
      try {
        await audio.start(config.data?.audio_capture_microphone ?? false)
      } catch (captureError) {
        setActionError((captureError as Error).message)
        return
      }
    }
    try {
      audio.connect((await action()).id)
    } catch {
      audio.stop() // el error ya lo muestra mutationConfig
    }
  }

  const handleStart = () =>
    isBrowserMode ? withCapture(() => create.mutateAsync(undefined)) : create.mutate(undefined)
  const handleResume = () => {
    if (!current) return
    if (isBrowserMode) void withCapture(() => resume.mutateAsync(current.id))
    else resume.mutate(current.id)
  }

  return (
    <>
      <h1 className="sr-only">Grabar</h1>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <span role="status">
            <StatusBadge status={status} />
          </span>
          {current && <span className="text-sm text-slate-500">{current.title}</span>}
        </div>
        <div className="flex gap-2">
          {current && status === 'stopped' && <DownloadButton transcriptionId={current.id} />}
          <RecorderControls
            status={status}
            pendingAction={pendingAction}
            onStart={() => void handleStart()}
            onPause={() => current && pause.mutate(current.id)}
            onResume={handleResume}
            onStop={() => current && stop.mutate(current.id)}
          />
        </div>
      </div>

      {error && <Alert onDismiss={actionError ? () => setActionError(null) : undefined}>{error}</Alert>}

      {isBrowserMode && !audio.isCapturing && status !== 'recording' && (
        <p className="text-sm text-slate-500">
          Al grabar, Chrome te pedirá qué compartir: elige <strong>Pantalla completa</strong> y activa el audio
          del sistema para captar todo lo que suena en el equipo.
        </p>
      )}

      {current && status === 'stopped' && stream.segments.length > 0 && renderSummary(current.id)}

      <TranscriptPanel segments={stream.segments} partial={stream.partial} status={status} />

      {config.data && (
        <p className="text-xs text-slate-400">
          Modelo {config.data.whisper_model} · {config.data.whisper_device.toUpperCase()} · todo se procesa
          en este equipo
        </p>
      )}
    </>
  )
}
