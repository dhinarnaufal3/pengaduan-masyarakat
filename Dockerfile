FROM node:22-bookworm-slim AS node
WORKDIR /app
COPY package.json package-lock.json ./
COPY frontend/package.json frontend/
COPY websocket-server/package.json websocket-server/
RUN npm ci --omit=dev

FROM python:3.12-slim-bookworm
WORKDIR /app
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY backend/requirements.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY . .
COPY --from=node /app/node_modules ./node_modules
CMD ["bash", "start.sh"]
