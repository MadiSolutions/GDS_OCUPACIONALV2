from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

class Rol(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    puede_login = models.BooleanField(default=False)
    email = models.EmailField(blank=True, null=True)
    usuarios_relacionados = models.ManyToManyField('Usuario', related_name='roles_asignados', blank=True)

    def __str__(self):
        return self.nombre

class UsuarioManager(BaseUserManager):
    def create_user(self, dni, correo, password=None, **extra_fields):
        if not correo:
            raise ValueError('El usuario debe tener un correo electrónico')
        email = self.normalize_email(correo)
        user = self.model(dni=dni, correo=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, dni, correo, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('estado', True)
        
        # Superuser needs a role, we'll try to get ID 1 or create a dummy one if not exists
        # This is tricky during migration, so we make rol nullable temporarily or assume it exists in seeding
        # For now, we will handle rol in the script, but here we require it? 
        # Better to make rol optional for superuser creation via CLI if possible, or provide a default.
        # But for 'python manage.py createsuperuser', it prompts for fields.
        # Let's assume we handle creation via our script mostly. 
        
        return self.create_user(dni, correo, password, **extra_fields)

class Usuario(AbstractBaseUser, PermissionsMixin):
    id_usuario = models.AutoField(primary_key=True)
    dni = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=200)
    direccion = models.CharField(max_length=255, blank=True, null=True)
    telefono = models.CharField(max_length=50, blank=True, null=True)
    correo = models.EmailField(max_length=254, unique=True) # Changed to unique for auth
    rol = models.ForeignKey(Rol, on_delete=models.SET_NULL, null=True, blank=True) # Nullable for safety
    # password field is inherited from AbstractBaseUser
    observacion = models.TextField(blank=True, null=True)
    estado = models.BooleanField(default=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = 'correo'
    REQUIRED_FIELDS = ['dni', 'nombre']

    def __str__(self):
        return f"{self.nombre} ({self.dni})"

class Empresa(models.Model):
    id_empresa = models.AutoField(primary_key=True)
    ruc = models.CharField(max_length=20, unique=True)
    razon_social = models.CharField(max_length=255)
    direccion = models.CharField(max_length=255, blank=True, null=True)
    
    # Contacto Principal
    nom_contacto = models.CharField(max_length=200, blank=True, null=True)
    num_contacto = models.CharField(max_length=50, blank=True, null=True)
    correo_contacto = models.EmailField(blank=True, null=True)
    cargo_contacto = models.CharField(max_length=100, blank=True, null=True)
    
    TARIFARIO_CHOICES = [
        ('A', 'Tarifario A'),

    ]
    
    PAGO_CHOICES = [
        ('CONTADO', 'CONTADO'),
        ('CREDITO', 'CRÉDITO'),
    ]

    tarifario = models.CharField(max_length=50, choices=TARIFARIO_CHOICES, default='A', blank=True, null=True)
    estado_subida = models.BooleanField(default=False)
    estado = models.BooleanField(default=True)
    tipo_pago = models.CharField(max_length=50, choices=PAGO_CHOICES, default='CONTADO', blank=True, null=True)
    contactos = models.JSONField(default=list, blank=True)

    def __str__(self):
        return self.razon_social

class Protocolo(models.Model):
    id_protocolo = models.AutoField(primary_key=True)
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='protocolos')
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True, null=True)
    lista_pruebas = models.TextField(blank=True, null=True) # JSON o lista separada por comas
    estado_subida = models.BooleanField(default=False)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} - {self.empresa.razon_social}"

class Proyecto(models.Model):
    id_proyecto = models.AutoField(primary_key=True)
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='proyectos')
    descripcion = models.TextField(blank=True, null=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"Proyecto {self.id_proyecto} - {self.empresa.razon_social}"

class Especialidad(models.Model):
    id_especialidad = models.AutoField(primary_key=True)
    especialidad = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True, null=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return self.especialidad

class Prueba(models.Model):
    id_prueba = models.AutoField(primary_key=True)
    especialidad = models.ForeignKey(Especialidad, on_delete=models.CASCADE, related_name='pruebas', db_column='id_especialidad')
    cod_interno = models.CharField(max_length=50, blank=True, null=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    estado_subida = models.BooleanField(default=False)
    estado = models.BooleanField(default=True)
    fam = models.CharField(max_length=100, blank=True, null=True)
    firma = models.CharField(max_length=255, blank=True, null=True) # Assuming strings for firma fields based on common patterns
    firma2 = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.descripcion or f"Prueba {self.id_prueba}"

    class Meta:
        db_table = 'ma_ocupacional_pruebas'
        verbose_name = 'Prueba'
        verbose_name_plural = 'Pruebas'

class PerfilLaboral(models.Model):
    id_perfil = models.AutoField(primary_key=True)
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='perfiles')
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} - {self.empresa.razon_social}"

    class Meta:
        db_table = 'ma_ocupacional_perfiles'
        verbose_name = 'Perfil Laboral'
        verbose_name_plural = 'Perfiles Laborales'

class DetallePerfilLaboral(models.Model):
    id_detalle = models.AutoField(primary_key=True)
    perfil = models.ForeignKey(PerfilLaboral, on_delete=models.CASCADE, related_name='detalles')
    prueba = models.ForeignKey(Prueba, on_delete=models.CASCADE, related_name='perfiles_detalle')
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.perfil.nombre} - {self.prueba.descripcion}"

    class Meta:
        db_table = 'ma_ocupacional_detalle_perfiles'
        verbose_name = 'Detalle Perfil'
        verbose_name_plural = 'Detalles Perfiles'
        unique_together = ('perfil', 'prueba')
