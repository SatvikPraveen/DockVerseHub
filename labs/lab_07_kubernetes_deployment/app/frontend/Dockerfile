FROM node:22-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Vite inlines VITE_* variables at build time. Empty (the default) means the
# app calls the API on its own origin (/api/...), which nginx below proxies.
# Set it only to call an API on another origin directly:
#   docker build --build-arg VITE_API_BASE_URL=http://host:5000 .
ARG VITE_API_BASE_URL=
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
RUN npm run build

# Production stage: nginx serves the bundle and proxies /api to the API
FROM nginx:1.30-alpine

# Where /api requests go; override per environment (see nginx.conf.template)
ENV API_UPSTREAM=http://api:5000

COPY nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80
