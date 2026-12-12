from django.core.wsgi import get_wsgi_application
import os
from mangum import Mangum

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django_app = get_wsgi_application()
app = Mangum(django_app)
