# Web image: build the React app with Node, then serve the static files with nginx.
# Build from reference/multi-service/ (see compose.yaml):
#   docker build -f frontend/Dockerfile .

# Stage 1: build. Node only exists here; it is not in the final image.
FROM node:24-alpine AS build
WORKDIR /web
# Dependencies first, so this layer is cached until package*.json changes
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: serve. Static files + nginx, which also forwards /api/<service>/ to each service.
FROM nginx:stable-alpine
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /web/dist /usr/share/nginx/html

EXPOSE 80
