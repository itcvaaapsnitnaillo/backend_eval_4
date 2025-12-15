from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.decorators import action

from .models import Zona, Sensor, Barrera, RegistroAcceso
from .serializadores import (Zona_Serializador, Sensor_Serializador, Barrera_Serializador, RegistroAcceso_Serializador,EventoCreacion_Serializador, PerfilSerializer, Perfil)

from django.contrib.auth.models import User




class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        # Verifica si el usuario está autenticado
        if not request.user.is_authenticated:
            return False
        
        # Verifica si el usuario tiene un perfil y el rol es ADMIN
        return request.user.is_superuser or (
            hasattr(request.user, 'perfil') and request.user.perfil.rol == 'ADMIN'
        )
    

class PerfilViewSet(viewsets.ModelViewSet):
    # ... (El ViewSet que creamos para que el Admin haga CRUD de todos los perfiles)
    queryset = Perfil.objects.all()
    serializer_class = PerfilSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]


class MiPerfilView(APIView):
  
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            # request.user es el usuario logueado. 
            # .perfil accede a la relación OneToOneField que definimos en models.py.
            perfil = request.user.perfil
            
            # Usamos el PerfilSerializer que ya creaste para formatear la respuesta
            serializer = PerfilSerializer(perfil) 
            
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception:
            # Esto se lanza si el usuario existe pero no tiene un objeto Perfil creado en el admin.
            return Response(
                {"error": "Perfil no encontrado. El usuario no tiene un rol asignado."}, 
                status=status.HTTP_404_NOT_FOUND
            )
    

class CanManageOwnSensor(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Admin siempre puede
        if IsAdminUser().has_permission(request, view):
            return True
        
        # OPERADOR solo puede si es un PATCH/PUT y es dueño del sensor
        if request.method in ['PUT', 'PATCH']:
            # Verifica si el usuario autenticado es el mismo al que está asignado el sensor
            is_owner = obj.usuario_asignado == request.user
            
            # Restricción adicional: si no es admin, solo puede cambiar el estado a PERDIDO
            if not request.user.is_superuser and 'estado' in request.data and len(request.data) == 1:
                return request.data['estado'] == 'PERDIDO' and is_owner
            
            # Si el operador intenta cambiar otro campo, se deniega
            if not request.user.is_superuser:
                return False
            
            return is_owner
        
        return request.user.is_authenticated

class ZonaViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsAdminUser] 
    queryset = Zona.objects.all()
    serializer_class = Zona_Serializador

class BarreraViewSet(viewsets.ModelViewSet):
    # CRUD completo de Barreras es SÓLO para ADMIN
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
    queryset = Barrera.objects.all()
    serializer_class = Barrera_Serializador
    
    # ... (Tu @action(detail=True, methods=['patch']) cambiar_estado va aquí)
    @action(detail=True, methods=['patch'])
    def cambiar_estado(self, request, pk=None):
        # ... (código de cambiar_estado que ya tenías)
        barrera = self.get_object()
        
        nuevo_estado = request.data.get('estado')
        if nuevo_estado not in ['ABIERTA', 'CERRADA']:
            return Response(
                {"error": "El campo 'estado' debe ser 'ABIERTA' o 'CERRADA'."},
                status=status.HTTP_400_BAD_REQUEST 
            )

        barrera.estado = nuevo_estado
        barrera.save()
        
        serializer = Barrera_Serializador(barrera)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class SensorViewSet(viewsets.ModelViewSet):
    queryset = Sensor.objects.all()
    serializer_class = Sensor_Serializador
    # Permiso base: todos autenticados.
    permission_classes = [permissions.IsAuthenticated] 

    def get_permissions(self):
        # Regla 1: Si es POST (crear), PUT o DELETE (CRUD), SÓLO el ADMIN puede hacerlo.
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAdminUser()]
        
        # Regla 2: Si es PATCH (actualizar), usamos la clase CanManageOwnSensor.
        if self.action == 'partial_update':
             return [permissions.IsAuthenticated(), CanManageOwnSensor()]
        
        # Regla 3: Si es GET (list o retrieve), todos autenticados pueden ver (Solo Lectura).
        return [permissions.IsAuthenticated()]

class RegistroAccesoViewSet(viewsets.GenericViewSet):
    # Ahora implementamos la lógica de filtrado en el list
    queryset = RegistroAcceso.objects.all().order_by('-fecha_hora')
    serializer_class = RegistroAcceso_Serializador
    permission_classes = [permissions.IsAuthenticated]
    
    # Sobreescribir get_queryset para filtrar por rol
    def get_queryset(self):
        # Si es un Administrador, ve TODOS los registros.
        if hasattr(self.request.user, 'perfil') and self.request.user.perfil.rol == 'ADMIN':
            return RegistroAcceso.objects.all().order_by('-fecha_hora')

        # Si es un Operador, solo ve los registros asociados a su tarjeta.
        return RegistroAcceso.objects.filter(
            sensor__usuario_asignado=self.request.user
        ).order_by('-fecha_hora')
    

    # POST /api/v1/eventos/
    def create(self, request):
        serializer_entrada = EventoCreacion_Serializador(data=request.data)
        
        if not serializer_entrada.is_valid():
            return Response(
                {"error": "Datos de entrada inválidos", "detalles": serializer_entrada.errors},
                status=status.HTTP_400_BAD_REQUEST 
            )
                    
        sensor_id = serializer_entrada.validated_data['sensor_id']
        zona_id = serializer_entrada.validated_data['zona_id']
        tipo_evento = serializer_entrada.validated_data['tipo_evento']

        try:
            sensor = Sensor.objects.get(pk=sensor_id)
            zona = Zona.objects.get(pk=zona_id)
        except Sensor.DoesNotExist:
            return Response(
                {"error": "Sensor no encontrado.", "detalle": f"El sensor con ID {sensor_id} no existe."},
                status=status.HTTP_404_NOT_FOUND 
            )
        except Zona.DoesNotExist:
            return Response(
                {"error": "Zona no encontrada.", "detalle": f"La zona con ID {zona_id} no existe."},
                status=status.HTTP_404_NOT_FOUND 
            )
        
        if sensor.estado == 'ACTIVO':
            resultado_acceso = 'PERMITIDO'
            observacion_log = f"Acceso permitido al sensor {sensor.mac} a la zona {zona.nombre}."
        else:
            resultado_acceso = 'DENEGADO'
            observacion_log = f"Acceso denegado. Estado del sensor: {sensor.estado}."
            
        registro = RegistroAcceso.objects.create(
            sensor=sensor,
            zona=zona,
            tipo_evento=tipo_evento,
            resultado=resultado_acceso,
            observacion=observacion_log
        )
        
        try:
            barrera = Barrera.objects.get(zona=zona)
            if resultado_acceso == 'PERMITIDO':
                barrera.estado = 'ABIERTA'
                barrera.save()
        except Barrera.DoesNotExist:
             pass 

        serializer_respuesta = RegistroAcceso_Serializador(registro)
        return Response(serializer_respuesta.data, status=status.HTTP_201_CREATED)



class ApiInfo(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        return Response({
            "nombre_proyecto": "SmartConnect - Control de Acceso REST API",
            "version": "1.0",
            "autor": "root",
            "correo": "root@smartconnect.cl",
            "descripcion": "API RESTful para el sistema de control de acceso de SmartConnect, gestionando Sensores, Zonas, Barreras y Registros de Eventos.",
            "entidades_crud": ["Zona", "Sensor", "Barrera"],
            "entidades_logs": ["RegistroAcceso"],
            "autenticacion": "JWT (JSON Web Tokens)"
        })