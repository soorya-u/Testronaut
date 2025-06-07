FROM node:20-slim AS builder

WORKDIR /app

RUN npm i -g pnpm@latest

COPY package.json pnpm*.yaml ./
RUN pnpm install

COPY resources/ resources/
COPY vite.config.ts ./
RUN pnpm run build

FROM php:8.2-fpm-alpine AS runner

RUN apk add --no-cache \
    bash \
    curl \
    libpng \
    libpng-dev \
    libjpeg-turbo-dev \
    freetype-dev \
    oniguruma-dev \
    libzip-dev \
    unzip \
    icu-dev \
    sqlite \
    git \
    nodejs \
    npm

COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

WORKDIR /var/www

COPY . .
COPY --from=builder /app/public/build ./public/build

RUN mkdir -p bootstrap/cache && chmod -R 775 storage bootstrap/cache

RUN composer install --optimize-autoloader --no-dev

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 9000

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["php-fpm"]