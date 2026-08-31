#!/bin/sh

# Exit immediately if a command exits with a non-zero status
set -e

# Wait for database to be ready
echo "Waiting for postgres..."
while ! python -c "
import socket
import sys
import os
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
    s.connect((os.environ.get('DB_HOST', 'db'), int(os.environ.get('DB_PORT', 5432))))
    s.close()
    sys.exit(0)
except Exception:
    sys.exit(1)
" ; do
  sleep 1
done
echo "PostgreSQL started"

# Run database migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Seed database
echo "Seeding database..."
python manage.py seed_data

# Execute the main container command
echo "Starting application..."
exec "$@"
