from rest_framework import viewsets
from django.contrib.auth.models import User
from rest_framework.permissions import AllowAny, IsAdminUser
from ..serializers import UserSerializer
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample

@extend_schema_view(
    list=extend_schema(
        summary='Listar usuarios',
        description='Obtiene una lista de todos los usuarios registrados en el sistema. Solo accesible para administradores.',
        tags=['Usuarios - Admin']
    ),
    retrieve=extend_schema(
        summary='Obtener usuario específico',
        description='Obtiene los detalles de un usuario específico por su ID.',
        tags=['Usuarios - Admin']
    ),
    create=extend_schema(
        summary='Registrar nuevo usuario',
        description='Crea una nueva cuenta de usuario. Este endpoint es público y no requiere autenticación.',
        tags=['Usuarios - Registro'],
        examples=[
            OpenApiExample(
                'Usuario Jugador',
                description='Ejemplo de registro de usuario estándar',
                value={
                    "username": "jugador123",
                    "email": "jugador@example.com",
                    "password": "miPassword123!"
                }
            ),
            OpenApiExample(
                'Usuario Admin',
                description='Ejemplo de registro de administrador',
                value={
                    "username": "admin_trivia",
                    "email": "admin@talana.com",
                    "password": "AdminSecure2024!"
                }
            )
        ]
    ),
    update=extend_schema(
        summary='Actualizar usuario completo',
        description='Actualiza todos los campos de un usuario existente. La contraseña será encriptada automáticamente.',
        tags=['Usuarios - Admin'],
        examples=[
            OpenApiExample(
                'Actualización completa',
                description='Ejemplo de actualización de todos los campos',
                value={
                    "username": "nuevo_username",
                    "email": "nuevo_email@example.com",
                    "password": "NuevaPassword123!"
                }
            )
        ]
    ),
    partial_update=extend_schema(
        summary='Actualizar usuario parcial',
        description='Actualiza campos específicos de un usuario existente. NOTA: Solo superadministradores pueden modificar is_staff.',
        tags=['Usuarios - Admin'],
        examples=[
            OpenApiExample(
                'Cambiar solo email',
                description='Ejemplo actualizando únicamente el email',
                value={
                    "email": "email_actualizado@example.com"
                }
            ),
            OpenApiExample(
                'Cambiar contraseña',
                description='Ejemplo actualizando únicamente la contraseña',
                value={
                    "password": "NuevaPasswordSegura2024!"
                }
            ),
            OpenApiExample(
                'Hacer administrador (solo superuser)',
                description='Ejemplo promoviendo un usuario a administrador. Requiere permisos de superadministrador.',
                value={
                    "is_staff": True
                }
            )
        ]
    ),
    destroy=extend_schema(
        summary='Eliminar usuario',
        description='Elimina permanentemente un usuario del sistema. Esta acción no se puede deshacer y eliminará todas sus participaciones.',
        tags=['Usuarios - Admin']
    )
)
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return super().get_permissions()
