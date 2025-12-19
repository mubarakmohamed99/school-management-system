#!/bin/bash

# Exit on error
set -e

# Set up logging
exec > >(tee -i /tmp/vercel_build.log)
exec 2>&1

echo "=== Starting Vercel Build ==="
echo "Current directory: $(pwd)"
echo "Python version: $(python --version)"

# Install Python dependencies
echo "\n=== Installing Dependencies ==="
pip install -r requirements.txt

# Collect static files
echo "\n=== Collecting Static Files ==="
python manage.py collectstatic --noinput

# Run migrations
echo "\n=== Running Migrations ==="
python manage.py migrate --noinput

echo "\n=== Build Completed Successfully ==="
