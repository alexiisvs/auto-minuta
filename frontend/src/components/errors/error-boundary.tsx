import { Component, type ErrorInfo, type ReactNode } from 'react'

type Props = { children: ReactNode }
type State = { hasError: boolean }

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false }

  static getDerivedStateFromError(): State {
    return { hasError: true }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('Error no controlado en la interfaz', error, info)
  }

  render() {
    if (!this.state.hasError) return this.props.children
    return (
      <div className="flex h-full flex-col items-center justify-center gap-3 text-slate-700" role="alert">
        <h2 className="text-lg font-semibold">Algo salió mal</h2>
        <button className="text-sm underline" onClick={() => window.location.reload()}>
          Recargar la página
        </button>
      </div>
    )
  }
}
