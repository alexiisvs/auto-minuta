import { Link, useParams } from 'react-router'

import { ArrowLeftIcon } from '@/components/ui/icons'
import { SummaryPanel } from '@/features/summaries/components/summary-panel'
import { TranscriptionDetail } from '@/features/transcriptions/components/transcription-detail'

export const TranscriptionRoute = () => {
  const { transcriptionId = '' } = useParams()
  return (
    <>
      <Link
        to="/grabaciones"
        className="inline-flex items-center gap-2 self-start text-sm font-medium text-indigo-700 hover:text-indigo-900"
      >
        <ArrowLeftIcon />
        Grabaciones
      </Link>
      <TranscriptionDetail
        transcriptionId={transcriptionId}
        renderSummary={(id) => <SummaryPanel key={id} transcriptionId={id} />}
      />
    </>
  )
}
