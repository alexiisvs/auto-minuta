export type SummaryContent = {
  overview: string
  topics: { title: string; detail: string }[]
  decisions: string[]
  action_items: { task: string; owner: string | null; due: string | null }[]
}

export type Summary = {
  id: string
  status: 'pending' | 'completed' | 'failed'
  model: string
  chunks_done: number
  chunks_total: number
  content: SummaryContent | null
  error: string | null
  created_at: string
}
