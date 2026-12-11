// Solo valores públicos: todo lo que se lee aquí termina en el código que descarga el navegador.
const apiUrl = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api/v1'

export const env = {
  API_URL: apiUrl,
  // El WebSocket usa el mismo host que la API, con ws:// o wss://.
  WS_URL: apiUrl.replace(/^http/, 'ws'),
} as const
