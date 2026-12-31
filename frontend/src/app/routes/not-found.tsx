import { Link } from 'react-router'

export const NotFoundRoute = () => (
  <div className="flex flex-1 flex-col items-center justify-center gap-2">
    <h1 className="text-lg font-semibold">Página no encontrada</h1>
    <Link to="/" className="text-sm font-medium text-indigo-700 hover:text-indigo-900">
      Volver al inicio
    </Link>
  </div>
)
