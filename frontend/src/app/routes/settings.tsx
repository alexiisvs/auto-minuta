import type { ReactNode } from 'react'

import { Alert } from '@/components/ui/alert'
import { useAppConfig } from '@/features/transcriptions/api/get-app-config'
import { useUser } from '@/lib/auth'

const Section = ({ title, children }: { title: string; children: ReactNode }) => (
  <section className="rounded-xl border border-slate-200 bg-white shadow-sm">
    <h2 className="border-b border-slate-200 px-5 py-3 font-medium">{title}</h2>
    <dl className="divide-y divide-slate-100">{children}</dl>
  </section>
)

const Row = ({ label, value }: { label: string; value: string }) => (
  <div className="flex justify-between gap-4 px-5 py-3 text-sm">
    <dt className="text-slate-500">{label}</dt>
    <dd className="truncate">{value}</dd>
  </div>
)

export const SettingsRoute = () => {
  const user = useUser()
  const config = useAppConfig()

  return (
    <>
      <h1 className="text-xl font-semibold">Configuración</h1>
      {user.data && (
        <Section title="Cuenta">
          <Row label="Usuario" value={user.data.username} />
        </Section>
      )}
      {config.isError && <Alert>{config.error.message}</Alert>}
      {config.data && (
        <Section title="Transcripción">
          <Row label="Modelo" value={config.data.whisper_model} />
          <Row label="Dispositivo" value={config.data.whisper_device.toUpperCase()} />
          <Row
            label="Captura de audio"
            value={config.data.audio_capture_mode === 'browser' ? 'Navegador' : 'Este equipo'}
          />
          <Row label="Versión" value={config.data.app_version} />
        </Section>
      )}
    </>
  )
}
