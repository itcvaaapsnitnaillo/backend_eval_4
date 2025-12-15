from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from control_acceso.views import (
    ZonaViewSet, 
    SensorViewSet, 
    BarreraViewSet, 
    RegistroAccesoViewSet,
    ApiInfo,
    PerfilViewSet,    
    MiPerfilView      
)
# ----------------------------------

from rest_framework_simplejwt.views import (TokenObtainPairView,TokenRefreshView,)

router = DefaultRouter()
router.register(r'zonas', ZonaViewSet, basename='zona')
router.register(r'sensores', SensorViewSet, basename='sensor')
router.register(r'barreras', BarreraViewSet, basename='barrera')
router.register(r'eventos', RegistroAccesoViewSet, basename='registro_acceso')
router.register(r'perfiles', PerfilViewSet, basename='perfil') # <-- ¡Añadido: Ruta de CRUD de Perfiles para Admin!

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Rutas de Autenticación
    path('api/v1/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/v1/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # --- RUTA PARA OBTENER EL PERFIL Y ROL DEL USUARIO LOGUEADO ---
    path('api/v1/mi-perfil/', MiPerfilView.as_view(), name='mi_perfil'), # <-- ¡Añadido: Ruta para la interfaz de Login/Perfil!
    # --------------------------------------------------------------
    
    path('api/info/', ApiInfo.as_view(), name='api_info'),
    
    # Rutas CRUD de la aplicación control_acceso
    path('api/v1/', include(router.urls)),
]