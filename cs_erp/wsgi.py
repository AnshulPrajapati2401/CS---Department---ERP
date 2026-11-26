"""WSGI config for cs_erp."""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cs_erp.settings")
application = get_wsgi_application()
