import { Outlet, useLocation } from 'react-router'

import { ProtectedRoute } from '@/components/auth/protected-route'
import { MainLayout, Page, type NavigationItem } from '@/components/layouts/main-layout'
import { ListIcon, MicIcon, SettingsIcon } from '@/components/ui/icons'
import { SummaryPanel } from '@/features/summaries/components/summary-panel'
import { RecordingIndicator } from '@/features/transcriptions/components/recording-indicator'
import { TranscriptionRecorder } from '@/features/transcriptions/components/transcription-recorder'

const navigation: NavigationItem[] = [
  { to: '/', label: 'Grabar', icon: <MicIcon />, indicator: <RecordingIndicator /> },
  { to: '/grabaciones', label: 'Grabaciones', icon: <ListIcon /> },
  { to: '/configuracion', label: 'Configuración', icon: <SettingsIcon /> },
]

export const RootRoute = () => {
  const isRecorder = useLocation().pathname === '/'

  return (
    <ProtectedRoute>
      <MainLayout navigation={navigation}>
        {/* Siempre montada: en modo browser, desmontarla cortaría el audio al cambiar de vista. */}
        <Page isHidden={!isRecorder}>
          <TranscriptionRecorder renderSummary={(id) => <SummaryPanel key={id} transcriptionId={id} />} />
        </Page>
        {!isRecorder && (
          <Page>
            <Outlet />
          </Page>
        )}
      </MainLayout>
    </ProtectedRoute>
  )
}
