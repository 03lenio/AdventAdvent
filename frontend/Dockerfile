# --- Stufe 1: Svelte-Frontend bauen -------------------------------------------
FROM node:22-alpine AS build

WORKDIR /frontend
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# --- Stufe 2: nginx liefert dist/ aus und leitet /api an das Backend weiter ----
FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /frontend/dist /usr/share/nginx/html

EXPOSE 80
