import { Link } from 'react-router'

import { Alert } from '@/components/ui/alert'

import { useTranscriptions } from '../api/get-transcriptions'
import { formatDate } from '../utils/format-date'
import { formatDuration } from '../utils/format-duration'

import { StatusBadge } from './status-badge'

/** Historial, de la más reciente a la más antigua (el orden lo entrega el backend). */
export const TranscriptionsList = () => {
  const { data: transcriptions, error } = useTranscriptions()

  if (!transcriptions) {
    return error ? <Alert>{error.message}</Alert> : <p className="text-sm text-slate-500">Cargando…</p>
  }

  if (transcriptions.length === 0) {
    return (
      <div className="flex flex-col items-center gap-4 rounded-xl border border-dashed border-slate-300 px-6 py-16">
        <p className="text-sm text-slate-500">Aún no tienes grabaciones.</p>
        <Link
          to="/"
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-indigo-700"
        >
          Ir a grabar
        </Link>
      </div>
    )
  }

  return (
    <ul className="divide-y divide-slate-100 rounded-xl border border-slate-200 bg-white shadow-sm">
      {transcriptions.map((transcription) => {
        const isActive = transcription.status !== 'stopped'
        return (
          <li key={transcription.id} className="group">
            <Link
              to={isActive ? '/' : `/grabaciones/${transcription.id}`}
              className="flex items-center gap-4 px-5 py-4 transition-colors group-first:rounded-t-xl group-last:rounded-b-xl hover:bg-indigo-50 focus-visible:outline-2 focus-visible:outline-indigo-600"
            >
              <span className="min-w-0 flex-1 truncate font-medium">{transcription.title}</span>
              {isActive && <StatusBadge status={transcription.status} />}
              <span className="shrink-0 text-sm text-slate-500">
                {formatDate(transcription.started_at)}
                {!isActive && ` · ${formatDuration(transcription.duration_seconds)}`}
              </span>
            </Link>
          </li>
        )
      })}
    </ul>
  )
}
