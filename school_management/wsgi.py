"""
WSGI config for school_management project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os
import sys
import logging
from pathlib import Path

# Add the project directory to the Python path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from django.core.wsgi import get_wsgi_application
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school_management.settings')
    
    # Initialize Django application
    application = get_wsgi_application()
    logger.info("WSGI application loaded successfully")
    
except Exception as e:
    logger.error("Error loading WSGI application: %s", str(e), exc_info=True)
    
    def application(environ, start_response):
        response_headers = [('Content-Type', 'text/plain')]
        start_response('500 Internal Server Error', response_headers)
        return [b'500 Server Error: Check server logs for details.']
