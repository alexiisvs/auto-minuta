import { useMutation, useQueryClient } from '@tanstack/react-query'

import { api } from '@/lib/api-client'
import type { MutationConfig } from '@/lib/react-query'

import type { Transcription } from '../types'

export const resumeTranscription = (transcriptionId: string): Promise<Transcription> =>
  api.post(`/transcriptions/${transcriptionId}/resume`)

type UseResumeTranscriptionOptions = {
  mutationConfig?: MutationConfig<typeof resumeTranscription>
}

export const useResumeTranscription = ({ mutationConfig }: UseResumeTranscriptionOptions = {}) => {
  const queryClient = useQueryClient()
  const { onSuccess, ...restConfig } = mutationConfig ?? {}

  return useMutation({
    ...restConfig,
    mutationFn: resumeTranscription,
    onSuccess: (...args) => {
      queryClient.invalidateQueries({ queryKey: ['transcriptions'] })
      onSuccess?.(...args)
    },
  })
}
