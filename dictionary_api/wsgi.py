"""
WSGI config for dictionary_api project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dictionary_api.settings')

application = get_wsgi_application()
