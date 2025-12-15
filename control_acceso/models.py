from django.db import models
from django.conf import settings


class Perfil(models.Model):
    ROLES = [
        ('ADMIN', 'Administrador'),
        ('OPERADOR', 'Operador'),
    ]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='perfil'
    )
    rol = models.CharField(max_length=10, choices=ROLES, default='OPERADOR')
    rut = models.CharField(max_length=12, unique=True, blank=True, null=True) # Campo adicional solicitado
    

    def __str__(self):
        return f"{self.usuario.username} ({self.rol})"

class Zona(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre de la Zona")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    def __str__(self):
        return self.nombre

class Barrera(models.Model):
    ESTADOS = [
        ('ABIERTA', 'Abierta'),
        ('CERRADA', 'Cerrada'),
    ]
    
    zona = models.OneToOneField(Zona, on_delete=models.CASCADE, related_name='barrera')
    descripcion = models.CharField(max_length=100)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='CERRADA')

    def __str__(self):
        return f"Barrera de {self.zona.nombre} - {self.estado}"

class Sensor(models.Model):
    ESTADOS = [
        ('ACTIVO', 'Activo'),
        ('INACTIVO', 'Inactivo'),
        ('PERDIDO', 'Perdido'),
        ('BLOQUEADO', 'Bloqueado'),
    ]
    usuario_asignado = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='sensores',
        verbose_name="Usuario Asignado"
    )
    mac = models.CharField(max_length=50, unique=True, verbose_name="Código UID/MAC")
    modelo = models.CharField(max_length=50, blank=True)
    zona_asignada = models.ForeignKey(Zona, on_delete=models.SET_NULL, null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='ACTIVO')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Sensor {self.mac} ({self.estado})"

class RegistroAcceso(models.Model):
    TIPOS = [
        ('ENTRADA', 'Intento de Entrada'),
        ('SALIDA', 'Intento de Salida'),
        ('MANUAL', 'Apertura Manual'),
    ]
    
    RESULTADOS = [
        ('PERMITIDO', 'Acceso Permitido'),
        ('DENEGADO', 'Acceso Denegado'),
    ]

    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, null=True, blank=True)
    zona = models.ForeignKey(Zona, on_delete=models.CASCADE)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    tipo_evento = models.CharField(max_length=20, choices=TIPOS)
    resultado = models.CharField(max_length=20, choices=RESULTADOS)
    observacion = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.fecha_hora} - {self.tipo_evento} - {self.resultado}"