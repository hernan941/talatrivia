from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser

from trivia_game.models import Question
from ..serializers import QuestionSerializer

from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample

@extend_schema_view(
    list=extend_schema(
        summary='Listar preguntas',
        description='Obtiene una lista de todas las preguntas disponibles en el sistema. Solo accesible para administradores.',
        tags=['Preguntas - Admin']
    ),
    retrieve=extend_schema(
        summary='Obtener pregunta específica',
        description='Obtiene los detalles completos de una pregunta específica por su ID. Incluye todas las opciones de respuesta.',
        tags=['Preguntas - Admin']
    ),
    create=extend_schema(
        summary='Crear nueva pregunta',
        description='Crea una nueva pregunta con sus opciones de respuesta. Se debe especificar cuál opción es la correcta.',
        tags=['Preguntas - Admin'],
        examples=[
            OpenApiExample(
                'Pregunta de RRHH Básica',
                description='Ejemplo de pregunta con dificultad fácil sobre Recursos Humanos',
                value={
                    "text": "¿Qué significa RRHH?",
                    "difficulty": "easy",
                    "is_active": True,
                    "answers": [
                        {
                            "text": "Recursos Humanos",
                            "is_correct": True
                        },
                        {
                            "text": "Relaciones Humanas",
                            "is_correct": False
                        },
                        {
                            "text": "Registro de Habilidades",
                            "is_correct": False
                        },
                        {
                            "text": "Responsabilidad Humanitaria",
                            "is_correct": False
                        }
                    ]
                }
            ),
            OpenApiExample(
                'Pregunta de Gestión de Talento',
                description='Ejemplo de pregunta con dificultad media sobre desarrollo organizacional',
                value={
                    "text": "¿Qué es el onboarding?",
                    "difficulty": "medium",
                    "is_active": True,
                    "answers": [
                        {
                            "text": "Proceso de integración de nuevos empleados",
                            "is_correct": True
                        },
                        {
                            "text": "Proceso de despido",
                            "is_correct": False
                        },
                        {
                            "text": "Evaluación de desempeño",
                            "is_correct": False
                        }
                    ]
                }
            )
        ]
    ),
    update=extend_schema(
        summary='Actualizar pregunta completa',
        description='Actualiza todos los campos de una pregunta existente. Dificultad puede ser: "easy", "medium", "hard"',
        tags=['Preguntas - Admin']
    ),
    partial_update=extend_schema(
        summary='Actualizar pregunta parcial',
        description='Actualiza campos específicos de una pregunta existente.',
        tags=['Preguntas - Admin']
    ),
    destroy=extend_schema(
        summary='Eliminar pregunta',
        description='Elimina permanentemente una pregunta del sistema. Esta acción no se puede deshacer.',
        tags=['Preguntas - Admin']
    )
)
class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [IsAdminUser]

