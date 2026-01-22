import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'GDS_Ocupacional.settings')
django.setup()

from core.models import Especialidad

# Data to insert
especialidades_data = [
    (1, 'MEDICINA OCUPACIONAL', 'MEDICINA OCUPACIONAL', True),
    (2, 'OFTALMOLOGIA', 'OFTALMOLOGIA', True),
    (4, 'OTORRINOLARINGOLOGIA', 'OTORRINOLARINGOLOGIA', True),
    (5, 'CARDIOLOGIA', 'CARDIOLOGIA', True),
    (6, 'GINECOLOGIA', 'GINECOLOGIA', True),
    (7, 'RADIOLOGIA', 'RADIOLOGIA', True),
    (8, 'LABORATORIO', 'LABORATORIO', True),
    (9, 'ODONTOLOGIA', 'ODONTOLOGIA', True),
    (10, 'PSICOLOGIA', 'PSICOLOGIA', True),
    (11, 'UROLOGIA', 'UROLOGIA', True),
    (12, 'NEUMOLOGIA', 'NEUMOLOGIA', True),
    (13, 'ENTREVISTA', 'ENTREVISTA', True),
    (14, 'TRIAJE', 'TRIAJE', True),
    (15, 'PRUEBA DE ESFUERZO', 'PRUEBA DE ESFUERZO', True),
    (16, 'PSICO SENSOMETRICO', 'PSICO SENSOMETRICO', True),
    (17, 'AUDIOMETRIA', 'AUDIOMETRIA', True),
    (18, 'ELECTROCARDIOGRAMA', 'ELECTROCARDIOGRAMA', True),
    (19, 'ESPIROMETRIA', 'ESPIROMETRIA', True),
    (20, 'OBSERVACIONES', 'OBSERVACIONES', True),
    (21, 'ADT MEDICA', 'ADT MEDICA', True),
    (22, 'ADT ADMINISTRATIVA', 'ADT ADMINISTRATIVA', True),
]

count = 0
for id_esp, nombre, desc, estado in especialidades_data:
    Especialidad.objects.create(
        id_especialidad=id_esp,
        especialidad=nombre,
        descripcion=desc,
        estado=estado
    )
    count += 1
    print(f"✓ Creada: {nombre}")

print(f"\n✅ Total: {count} especialidades agregadas correctamente")
