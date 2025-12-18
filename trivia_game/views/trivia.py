from django.db.models import Sum
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample


from trivia_game.models import Trivia, TriviaParticipation
from ..serializers import TriviaDetailSerializer, TriviaRankingSerializer, TriviaSerializer, UserAnswerSerializer

@extend_schema_view(
    list=extend_schema(
        summary='Listar trivias disponibles',
        description='Obtiene una lista de todas las trivias activas disponibles para jugar.',
        tags=['Trivias - Gameplay']
    ),
    retrieve=extend_schema(
        summary='Ver detalles de trivia',
        description='Obtiene los detalles completos de una trivia específica para comenzar a jugar, incluyendo preguntas y opciones.',
        tags=['Trivias - Gameplay']
    ),
    create=extend_schema(
        summary='Crear nueva trivia',
        description='Crea una nueva trivia con preguntas seleccionadas. Solo para administradores y creadores de contenido.',
        tags=['Trivias - Admin'],
        examples=[
            OpenApiExample(
                'Trivia de RRHH Básico',
                description='Ejemplo de trivia con preguntas fundamentales de Recursos Humanos',
                value={
                    "name": "RRHH para Principiantes",
                    "description": "Conceptos básicos de Recursos Humanos y gestión de personal",
                    "is_active": True,
                    "questions": [1, 3, 7, 10, 12]
                }
            ),
            OpenApiExample(
                'Trivia de Gestión Avanzada',
                description='Ejemplo de trivia para profesionales de RRHH con experiencia',
                value={
                    "name": "Gestión Estratégica de Talento",
                    "description": "Preguntas avanzadas sobre liderazgo, compensaciones y desarrollo organizacional",
                    "is_active": True,
                    "questions": [6, 13, 17, 24, 32, 45]
                }
            )
        ]
    ),
    update=extend_schema(
        summary='Actualizar trivia completa',
        description='Actualiza todos los campos de una trivia existente. Solo para administradores.',
        tags=['Trivias - Admin']
    ),
    partial_update=extend_schema(
        summary='Actualizar trivia parcial',
        description='Actualiza campos específicos de una trivia existente. Solo para administradores.',
        tags=['Trivias - Admin']
    ),
    destroy=extend_schema(
        summary='Eliminar trivia',
        description='Elimina permanentemente una trivia del sistema. Solo para administradores.',
        tags=['Trivias - Admin']
    )
)
class TriviaViewSet(viewsets.ModelViewSet):
    queryset = Trivia.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAdminUser()]
    
    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return TriviaDetailSerializer
        return TriviaSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @extend_schema(
        request=UserAnswerSerializer,
        responses={201: UserAnswerSerializer},
        description='Envía una respuesta del usuario a una pregunta específica de la trivia. Calcula automáticamente los puntos según la dificultad.',
        summary='Enviar respuesta a pregunta',
        tags=['Trivias - Gameplay'],
        examples=[
            OpenApiExample(
                'Respuesta sobre onboarding',
                description='Ejemplo enviando respuesta sobre procesos de integración',
                value={
                    "question_id": 3,
                    "selected_option_id": 26
                }
            ),
            OpenApiExample(
                'Respuesta sobre KPIs',
                description='Ejemplo enviando respuesta sobre indicadores de desempeño',
                value={
                    "question_id": 4,
                    "selected_option_id": 36
                }
            )
        ]
    )
    @action(detail=True, methods=['post'], url_path='submit')
    def submit_answer(self, request, pk=None) -> Response:
        trivia = self.get_object()
        participation = TriviaParticipation.objects.get(user=request.user, trivia=trivia)

        serializer = UserAnswerSerializer(data=request.data, context={'participation': participation})
        serializer.is_valid(raise_exception=True)
        user_answer = serializer.save(participation=participation)
        
        return Response({
            "status": "Respuesta guardada",
            "is_correct": user_answer.is_correct,
            "points_awarded": user_answer.points_earned
        }, status=201)

    @extend_schema(
        responses={200: TriviaRankingSerializer(many=True)},
        description='Obtiene el ranking de participantes de la trivia ordenado por puntaje total y tiempo de inicio.',
        summary='Ver ranking de trivia',
        tags=['Trivias - Gameplay'],
        examples=[
            OpenApiExample(
                'Ranking de ejemplo',
                description='Estructura de respuesta del ranking',
                value=[
                    {
                        "username": "jugador_pro",
                        "total_score": 15,
                        "completed_at": "2024-01-15T14:30:00Z",
                        "position": 1
                    },
                    {
                        "username": "estudiante_01",
                        "total_score": 12,
                        "completed_at": "2024-01-15T14:45:00Z",
                        "position": 2
                    }
                ]
            )
        ]
    )
    @action(detail=True, methods=['get'])
    def ranking(self, request, pk=None) -> Response:
        trivia = self.get_object()

        participations = trivia.participations.select_related('user').annotate(
            total_score=Sum('answers__points_earned')
        ).order_by('-total_score', 'started_at')

        serializer = TriviaRankingSerializer(participations, context={'participations_list': list(participations)}, many=True)

        return Response(serializer.data)
