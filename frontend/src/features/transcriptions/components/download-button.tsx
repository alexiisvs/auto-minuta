import { getTranscriptionExportUrl } from '../api/export-transcription'

export const DownloadButton = ({ transcriptionId }: { transcriptionId: string }) => (
  <a
    href={getTranscriptionExportUrl(transcriptionId)}
    className="inline-flex items-center gap-2 rounded-lg bg-white px-4 py-2 text-sm font-medium text-slate-800 shadow-sm ring-1 ring-slate-300 hover:bg-slate-50"
  >
    Descargar .md
  </a>
)
