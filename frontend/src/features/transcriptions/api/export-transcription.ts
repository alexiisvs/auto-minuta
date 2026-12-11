import { env } from '@/config/env'

/** URL de descarga del .md: el backend responde con Content-Disposition: attachment. */
export const getTranscriptionExportUrl = (transcriptionId: string) =>
  `${env.API_URL}/transcriptions/${transcriptionId}/export`
