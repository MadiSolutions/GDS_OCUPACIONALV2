from django.db import migrations

def migrate_contacts_to_json(apps, schema_editor):
    Empresa = apps.get_model('core', 'Empresa')
    for empresa in Empresa.objects.all():
        # If there's existing contact data in old fields, migrate it
        if empresa.nom_contacto or empresa.correo_contacto or empresa.num_contacto:
            contactos = [{
                'nombre': empresa.nom_contacto or '',
                'email': empresa.correo_contacto or '',
                'telefono': empresa.num_contacto or '',
                'cargo': empresa.cargo_contacto or ''
            }]
            empresa.contactos = contactos
            empresa.save()

class Migration(migrations.Migration):

    dependencies = [
        ('core', '0008_add_json_contacts'),
    ]

    operations = [
        migrations.RunPython(migrate_contacts_to_json, reverse_code=migrations.RunPython.noop),
    ]
