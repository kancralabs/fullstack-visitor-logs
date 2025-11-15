#!/bin/bash
set -e

echo "Starting Visitor Logs API..."
echo "Waiting for database to be ready..."

# Wait for database
while ! nc -z postgres 5432; do
  echo "Waiting for postgres..."
  sleep 1
done

echo "Database is ready!"

# Initialize database tables
echo "Creating database tables..."
python init_db.py

# Start the Flask application
echo "Starting Flask application..."
exec python app.py
