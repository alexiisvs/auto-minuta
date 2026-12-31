// Solo valores públicos: todo lo que se lee aquí termina en el código que descarga el navegador.
// Por defecto, el mismo host de la página: si se abre en localhost y la API está en 127.0.0.1, son
// sitios distintos para el navegador y no envía la cookie de la sesión.
const apiUrl = import.meta.env.VITE_API_URL ?? `http://${window.location.hostname}:8000/api/v1`

export const env = {
  API_URL: apiUrl,
  // El WebSocket usa el mismo host que la API, con ws:// o wss://.
  WS_URL: apiUrl.replace(/^http/, 'ws'),
} as const
