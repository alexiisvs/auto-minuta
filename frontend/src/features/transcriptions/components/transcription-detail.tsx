import type { ReactNode } from 'react'
import { Navigate } from 'react-router'

import { Alert } from '@/components/ui/alert'

import { useTranscription } from '../api/get-transcription'
import { formatDate } from '../utils/format-date'
import { formatDuration } from '../utils/format-duration'
import { formatTimestamp } from '../utils/format-timestamp'

import { DownloadButton } from './download-button'

type TranscriptionDetailProps = {
  transcriptionId: string
  /** Resumen, que es de otra feature. Solo se muestra si hay texto que resumir. */
  renderSummary: (transcriptionId: string) => ReactNode
}

export const TranscriptionDetail = ({ transcriptionId, renderSummary }: TranscriptionDetailProps) => {
  const { data: transcription, error } = useTranscription(transcriptionId)

  if (!transcription) {
    return error ? <Alert>{error.message}</Alert> : <p className="text-sm text-slate-500">Cargando…</p>
  }
  // Una grabación en curso se ve en vivo en la grabadora.
  if (transcription.status !== 'stopped') return <Navigate to="/" replace />

  return (
    <>
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <h1 className="text-xl font-semibold break-words">{transcription.title}</h1>
          <p className="mt-1 text-sm text-slate-500">
            {formatDate(transcription.started_at)} · {formatDuration(transcription.duration_seconds)}
          </p>
        </div>
        <DownloadButton transcriptionId={transcription.id} />
      </div>
      {transcription.segments.length > 0 && renderSummary(transcription.id)}
      <section
        aria-label="Transcripción"
        className="min-h-64 flex-1 overflow-y-auto rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
      >
        {transcription.segments.length === 0 ? (
          <p className="text-sm text-slate-500">Esta grabación no tiene texto.</p>
        ) : (
          <ol className="space-y-3">
            {transcription.segments.map((segment) => (
              <li key={segment.id} className="flex gap-3 leading-relaxed">
                <span className="shrink-0 pt-0.5 font-mono text-xs text-slate-500">
                  {formatTimestamp(segment.start_seconds)}
                </span>
                <span>{segment.text}</span>
              </li>
            ))}
          </ol>
        )}
      </section>
    </>
  )
}
