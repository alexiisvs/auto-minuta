# Frontend para desarrollo con docker compose: servidor de Vite con recarga en caliente.
FROM node:22-alpine

WORKDIR /app
RUN chown node:node /app
USER node

COPY --chown=node:node package.json package-lock.json ./
RUN npm ci

COPY --chown=node:node . .

EXPOSE 5173
# 0.0.0.0 dentro del contenedor; docker compose publica el puerto solo en 127.0.0.1.
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
