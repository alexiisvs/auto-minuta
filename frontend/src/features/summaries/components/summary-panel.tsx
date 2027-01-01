import type { ReactNode } from 'react'

import { Alert } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { SparklesIcon } from '@/components/ui/icons'

import { useGenerateSummary } from '../api/generate-summary'
import { useSummary } from '../api/get-summary'
import type { Summary, SummaryContent } from '../types'

const Section = ({ title, children }: { title: string; children: ReactNode }) => (
  <div>
    <h3 className="text-sm font-medium text-slate-500">{title}</h3>
    {children}
  </div>
)

const Content = ({ content }: { content: SummaryContent }) => (
  <div className="space-y-4 leading-relaxed">
    <p>{content.overview}</p>
    {content.topics.length > 0 && (
      <Section title="Temas">
        <ul className="mt-1 space-y-2">
          {content.topics.map((topic, index) => (
            <li key={index}>
              <span className="font-medium">{topic.title}.</span> {topic.detail}
            </li>
          ))}
        </ul>
      </Section>
    )}
    {content.decisions.length > 0 && (
      <Section title="Decisiones">
        <ul className="mt-1 list-disc space-y-1 pl-5">
          {content.decisions.map((decision, index) => (
            <li key={index}>{decision}</li>
          ))}
        </ul>
      </Section>
    )}
    {content.action_items.length > 0 && (
      <Section title="Tareas">
        <ul className="mt-1 list-disc space-y-1 pl-5">
          {content.action_items.map(({ task, owner, due }, index) => (
            <li key={index}>
              {task}
              {(owner || due) && (
                <span className="text-sm text-slate-500"> — {[owner, due].filter(Boolean).join(' · ')}</span>
              )}
            </li>
          ))}
        </ul>
      </Section>
    )}
    <p className="text-xs text-slate-500">Generado por un modelo de lenguaje: puede tener errores.</p>
  </div>
)

const Progress = ({ summary }: { summary: Summary }) => (
  <p role="status" className="flex items-center gap-3 text-sm text-slate-500">
    <span
      className="size-4 shrink-0 animate-spin rounded-full border-2 border-indigo-600 border-t-transparent"
      aria-hidden
    />
    {summary.chunks_done < summary.chunks_total
      ? `Leyendo la transcripción (parte ${summary.chunks_done + 1} de ${summary.chunks_total})…`
      : 'Redactando el resumen…'}{' '}
    Puede tardar varios minutos; puedes salir de esta página.
  </p>
)

/** Resumen de una grabación finalizada. Solo se genera cuando el usuario lo pide. */
export const SummaryPanel = ({ transcriptionId }: { transcriptionId: string }) => {
  const { data: summary, error: loadError } = useSummary(transcriptionId)
  const generate = useGenerateSummary(transcriptionId)

  if (summary === undefined) return loadError ? <Alert>{loadError.message}</Alert> : null

  const error = generate.error?.message ?? (summary?.status === 'failed' ? summary.error : null)
  const label = { completed: 'Volver a generar', failed: 'Reintentar' }

  return (
    <section
      aria-label="Resumen"
      className="flex shrink-0 flex-col gap-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
    >
      <div className="flex items-center justify-between gap-4">
        <h2 className="font-medium">Resumen</h2>
        {summary?.status !== 'pending' && (
          <Button
            variant={summary?.status === 'completed' ? 'secondary' : 'accent'}
            isLoading={generate.isPending}
            onClick={() => generate.mutate()}
          >
            {!generate.isPending && <SparklesIcon />}
            {summary ? label[summary.status] : 'Generar resumen'}
          </Button>
        )}
      </div>
      {error && <Alert>{error}</Alert>}
      {summary?.status === 'pending' && <Progress summary={summary} />}
      {summary?.content && <Content content={summary.content} />}
    </section>
  )
}
