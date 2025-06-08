#!/bin/sh

set -e

chown -R www-data:www-data /var/www/storage /var/www/bootstrap/cache
chmod -R 775 /var/www/storage /var/www/bootstrap/cache

if [ -z "$APP_KEY" ] || [ "$APP_KEY" = "base64:" ]; then
    php artisan key:generate --force
fi

if [ ! -f /var/www/bootstrap/cache/config.php ]; then
    php artisan config:cache
fi

if [ ! -f /var/www/bootstrap/cache/routes.php ]; then
    php artisan route:cache || echo "⚠️ Route cache failed (possibly due to closure routes)"
fi

php artisan serve --host=0.0.0.0 --port=8000
