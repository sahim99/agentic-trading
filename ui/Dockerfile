FROM node:24-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
ARG NEXT_PUBLIC_LOCAL_API=http://localhost:8000
ENV NEXT_PUBLIC_LOCAL_API=$NEXT_PUBLIC_LOCAL_API NEXT_TELEMETRY_DISABLED=1
RUN npm run build
FROM nginx:alpine
COPY --from=build /app/out /usr/share/nginx/html
EXPOSE 80
