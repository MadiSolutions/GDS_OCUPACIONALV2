import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'GDS_Ocupacional.settings')
django.setup()

from core.models import Especialidad

# Delete all records
count = Especialidad.objects.all().count()
Especialidad.objects.all().delete()

print(f"✓ Eliminados {count} registros de la tabla Especialidad")
