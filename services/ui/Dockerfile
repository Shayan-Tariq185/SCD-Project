FROM node:26.13.1-alpine AS build
WORKDIR /ui
COPY services/ui/package.json services/ui/package-lock.json ./
RUN npm ci
COPY services/ui/ ./
RUN npm run build

FROM nginx/nginx-unprivileged:1.30.8-alpine-slim
USER root
RUN apk add --no-cache --upgrade \
    'busybox>=1.37.0-r32' \
    'busybox-binsh>=1.37.0-r32' \
    'ssl_client>=1.37.0-r32' \
    'libcrypto3>=3.5.10-r0' \
    'libssl3>=3.5.10-r0'
COPY --from=build --chown=101:101 /ui/dist/ /usr/share/nginx/html/
COPY services/ui/nginx.conf /etc/nginx/scd.template
COPY services/ui/start.sh /scd-start.sh
RUN chmod 755 /scd-start.sh && rm -f /etc/nginx/conf.d/default.conf && chown 101:101 /etc/nginx/conf.d
USER 101:101
EXPOSE 8080
ENTRYPOINT ["/scd-start.sh"]
