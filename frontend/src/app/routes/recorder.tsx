import { MainLayout } from '@/components/layouts/main-layout'
import { TranscriptionRecorder } from '@/features/transcriptions/components/transcription-recorder'

export const RecorderRoute = () => (
  <MainLayout>
    <TranscriptionRecorder />
  </MainLayout>
)
