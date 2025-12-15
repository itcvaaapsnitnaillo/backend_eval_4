from rest_framework import serializers
from .models import Zona, Sensor, Barrera, RegistroAcceso, Perfil
from django.contrib.auth.models import User

class PerfilSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='usuario.username', read_only=True) 

    class Meta:
        model = Perfil
        fields = ['id', 'username', 'rol', 'rut']

class Zona_Serializador(serializers.ModelSerializer):
    class Meta:
        model = Zona
        fields = ['id', 'nombre', 'descripcion']
        extra_kwargs = {
            'nombre': {'required': True},
        }

class Barrera_Serializador(serializers.ModelSerializer):
    zona_nombre = serializers.ReadOnlyField(source='zona.nombre') 
    
    class Meta:
        model = Barrera
        fields = ['id', 'zona', 'zona_nombre', 'descripcion', 'estado']
        read_only_fields = ('zona_nombre',) 

class Sensor_Serializador(serializers.ModelSerializer):
    #zona_asignada_nombre = serializers.ReadOnlyField(source='zona_asignada.nombre')
    usuario_nombre_completo = serializers.SerializerMethodField()
    zona_asignada_nombre = serializers.ReadOnlyField(source='zona_asignada.nombre')
    class Meta:
        model = Sensor
        fields = ['id', 'mac', 'modelo', 'usuario_asignado', 'zona_asignada', 'zona_asignada_nombre', 'estado', 'fecha_registro']
        read_only_fields = ('fecha_registro', 'usuario_nombre_completo', 'zona_asignada_nombre')
        
        extra_kwargs = {
            'mac': {'required': True},
        }

    def get_usuario_nombre_completo(self, obj):
        if obj.usuario_asignado:
            user = obj.usuario_asignado
            return f"{user.first_name} {user.last_name}"
        return "No Asignado"

class RegistroAcceso_Serializador(serializers.ModelSerializer):
    sensor_mac = serializers.ReadOnlyField(source='sensor.mac')
    zona_nombre = serializers.ReadOnlyField(source='zona.nombre')
    
    class Meta:
        model = RegistroAcceso
        fields = ['id', 'sensor', 'sensor_mac', 'zona', 'zona_nombre', 'fecha_hora', 'tipo_evento', 'resultado', 'observacion']
        read_only_fields = ('fecha_hora', 'resultado', 'observacion', 'sensor_mac', 'zona_nombre') 

class EventoCreacion_Serializador(serializers.Serializer):
    sensor_id = serializers.IntegerField()
    zona_id = serializers.IntegerField()
    tipo_evento = serializers.CharField(max_length=20)
    
    def validate(self, data):
        if not data.get('sensor_id'):
            raise serializers.ValidationError("El ID del sensor es obligatorio.")
        if not data.get('zona_id'):
            raise serializers.ValidationError("El ID de la zona es obligatorio.")
        return data