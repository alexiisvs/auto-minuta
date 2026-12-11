import type { ReactNode } from 'react'

export const MainLayout = ({ children }: { children: ReactNode }) => (
  <div className="flex h-full flex-col bg-slate-50 text-slate-900">
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-4xl items-center gap-2 px-6 py-4">
        <span className="text-xl" aria-hidden>
          📝
        </span>
        <h1 className="text-lg font-semibold">auto-minuta</h1>
      </div>
    </header>
    <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-4 overflow-hidden px-6 py-6">
      {children}
    </main>
  </div>
)
