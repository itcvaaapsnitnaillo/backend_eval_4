from django.contrib import admin
from .models import Zona, Sensor, Barrera, RegistroAcceso

admin.site.register(Zona)
admin.site.register(Sensor)
admin.site.register(Barrera)
admin.site.register(RegistroAcceso)