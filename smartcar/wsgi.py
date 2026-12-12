"""
WSGI config for smartcar project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import logging
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartcar.settings')

application = get_wsgi_application()

# Vercel has no release step: apply migrations (and seed the admin account) on cold start.
if os.getenv("VERCEL"):
    from django.core.management import call_command

    try:
        call_command("migrate", interactive=False, verbosity=0)
    except Exception:
        logging.getLogger("django.request").exception("Startup migrate failed")

# Vercel's Python runtime looks for a variable named "app".
app = application
