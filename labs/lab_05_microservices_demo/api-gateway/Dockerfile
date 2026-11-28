# File Location: labs/lab_05_microservices_demo/api-gateway/Dockerfile

FROM node:22-alpine AS middleware-builder

WORKDIR /app

# Copy middleware files
COPY auth-middleware.js .
COPY package.json .

# Install dependencies
RUN npm install

# Nginx with custom middleware
FROM nginx:alpine AS base

# Install Node.js for middleware
RUN apk add --no-cache nodejs npm curl

WORKDIR /app

# Copy middleware from builder
COPY --from=middleware-builder /app /app

# Development stage
FROM base AS development

# Copy configuration files
COPY nginx.conf /etc/nginx/nginx.conf

# Create log directories
RUN mkdir -p /var/log/nginx /var/cache/nginx

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost/health || exit 1

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

# Production stage
FROM base AS production

# Copy optimized configurations
COPY nginx.conf /etc/nginx/nginx.conf

# Security enhancements
# Note: nginx user/group already exists in Alpine, so we just ensure proper permissions
RUN mkdir -p /var/log/nginx /var/cache/nginx /etc/nginx/ssl && \
    chown -R nginx:nginx /var/log/nginx && \
    chown -R nginx:nginx /var/cache/nginx && \
    chown -R nginx:nginx /etc/nginx/ssl

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost/health || exit 1

# Labels
LABEL maintainer="DockVerseHub" \
      version="1.0" \
      description="API Gateway with rate limiting and authentication"

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]