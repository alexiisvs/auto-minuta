import { DownloadIcon } from '@/components/ui/icons'

import { getTranscriptionExportUrl } from '../api/export-transcription'

export const DownloadButton = ({ transcriptionId }: { transcriptionId: string }) => (
  <a
    href={getTranscriptionExportUrl(transcriptionId)}
    className="inline-flex shrink-0 items-center gap-2 rounded-lg bg-white px-4 py-2 text-sm font-medium text-indigo-700 shadow-sm ring-1 ring-indigo-200 hover:bg-indigo-50"
  >
    <DownloadIcon />
    Descargar .md
  </a>
)
