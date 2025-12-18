"""
Modelos de datos para TalaTrivia - Juego de Trivia de RRHH.

Este módulo contiene los modelos principales del sistema:
- User: Usa el modelo base de Django (django.contrib.auth.User)
- Question: Preguntas con niveles de dificultad
- Answer: Opciones de respuesta para cada pregunta
- Trivia: Trivias que agrupan preguntas y usuarios asignados
- TriviaParticipation: Registro de participación y puntaje de usuarios
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.db.models.aggregates import Sum
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Question(models.Model):
    """
    Modelo para representar una pregunta de trivia.
    
    Cada pregunta tiene un nivel de dificultad asociado que determina
    automáticamente el puntaje: Fácil=1, Medio=2, Difícil=3.
    """
    
    class Difficulty(models.TextChoices):
        """Enum para los niveles de dificultad de las preguntas."""
        EASY = 'easy', _('Fácil')
        MEDIUM = 'medium', _('Medio')
        HARD = 'hard', _('Difícil')
    
    DIFFICULTY_SCORE_MAP = {
        Difficulty.EASY: 1,
        Difficulty.MEDIUM: 2,
        Difficulty.HARD: 3,
    }
    
    text = models.TextField(
        verbose_name=_('Texto de la pregunta'),
        help_text=_('El enunciado completo de la pregunta')
    )
    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.EASY,
        verbose_name=_('Dificultad'),
        help_text=_('Nivel de dificultad de la pregunta')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Activa'),
        help_text=_('Indica si la pregunta está disponible para uso')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Fecha de creación')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Última actualización')
    )
    
    class Meta:
        verbose_name = _('Pregunta')
        verbose_name_plural = _('Preguntas')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.text[:50]}..." if len(self.text) > 50 else self.text
    
    @property
    def score(self) -> int:
        return self.DIFFICULTY_SCORE_MAP.get(self.difficulty, 1)


class Answer(models.Model):
    """
    Modelo para las opciones de respuesta de una pregunta.
    
    Cada pregunta puede tener múltiples opciones, pero solo una puede ser marcada como correcta.
    """
    
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answer_options',
        verbose_name=_('Pregunta')
    )
    text = models.CharField(
        max_length=500,
        verbose_name=_('Texto de la opción'),
        help_text=_('El texto de esta opción de respuesta')
    )
    is_correct = models.BooleanField(
        default=False,
        verbose_name=_('Es correcta'),
        help_text=_('Indica si esta es la respuesta correcta')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Fecha de creación')
    )
    
    class Meta:
        verbose_name = _('Opción de respuesta')
        verbose_name_plural = _('Opciones de respuesta')
        ordering = ['id']
    
    def __str__(self):
        correct_indicator = " ✓" if self.is_correct else ""
        return f"{self.text[:30]}{correct_indicator}"


class Trivia(models.Model):
    """
    Modelo para representar una trivia/cuestionario.
    Una trivia agrupa múltiples preguntas y puede ser asignada
    a múltiples usuarios.
    """
    
    name = models.CharField(
        max_length=200,
        verbose_name=_('Nombre'),
        help_text=_('Nombre identificador de la trivia')
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('Descripción'),
        help_text=_('Descripción detallada de la trivia')
    )
    questions = models.ManyToManyField(
        Question,
        through='TriviaQuestion',
        related_name='trivias',
        blank=True,
        verbose_name=_('Preguntas'),
        help_text=_('Preguntas incluidas en esta trivia')
    )
    assigned_users = models.ManyToManyField(
        User,
        related_name='assigned_trivias',
        blank=True,
        verbose_name=_('Usuarios asignados'),
        help_text=_('Usuarios que pueden participar en esta trivia')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Activa'),
        help_text=_('Indica si la trivia está disponible')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Fecha de creación')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Última actualización')
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_trivias',
        verbose_name=_('Creado por'),
        help_text=_('Usuario que creó esta trivia')
    )
    
    class Meta:
        verbose_name = _('Trivia')
        verbose_name_plural = _('Trivias')
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def total_questions(self) -> int:
        """Retorna el número total de preguntas en la trivia."""
        return self.trivia_questions.count()
    
    @property
    def max_possible_score(self) -> int:
        return sum(tq.question.score for tq in self.trivia_questions.all())
    
    def get_ordered_questions(self):
        """
        Retorna las preguntas ordenadas según su posición en la trivia.
        
        Returns:
            QuerySet de Question ordenadas por order
        """
        return self.questions.order_by('trivia_questions__order')

class TriviaQuestion(models.Model):
    """
    Tabla intermedia entre Trivia y Question.
    
    Permite asignar un orden específico a cada pregunta dentro de una trivia.
    Esto es útil para controlar el flujo del juego y la dificultad progresiva.
    """
    
    trivia = models.ForeignKey(
        Trivia,
        on_delete=models.CASCADE,
        related_name='trivia_questions',
        verbose_name=_('Trivia')
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='trivia_questions',
        verbose_name=_('Pregunta')
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Orden'),
        help_text=_('Posición de la pregunta en la trivia (menor = primero)')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Fecha de asignación')
    )

    
    class Meta:
        verbose_name = _('Pregunta de Trivia')
        verbose_name_plural = _('Preguntas de Trivias')
        ordering = ['order']
        unique_together = ['trivia', 'question']
        indexes = [
            models.Index(fields=['trivia', 'order']),
        ]
    
    def __str__(self):
        return f"{self.trivia.name} - Pregunta #{self.order}: {self.question.text[:30]}"

class TriviaParticipation(models.Model):
    """
    Modelo para registrar la participación de un usuario en una trivia.
    
    Almacena el puntaje final obtenido y metadata de la participación.
    """
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='trivia_participations',
        verbose_name=_('Usuario')
    )
    trivia = models.ForeignKey(
        Trivia,
        on_delete=models.CASCADE,
        related_name='participations',
        verbose_name=_('Trivia')
    )
    started_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Fecha de inicio')
    )

    @property
    def score(self):
        return self.answers.aggregate(total=models.Sum('points_earned'))['total'] or 0
    
    class Meta:
        verbose_name = _('Participación en Trivia')
        verbose_name_plural = _('Participaciones en Trivias')
        ordering = ['-started_at']
        unique_together = ['user', 'trivia']
    
    def __str__(self):
        return f"{self.user.username} - {self.trivia.name} ({self.score} pts)"

class UserAnswer(models.Model):
    participation = models.ForeignKey(
        TriviaParticipation,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name=_('Participación')
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='user_answers',
        verbose_name=_('Pregunta')
    )
    selected_option = models.ForeignKey(
        Answer,
        on_delete=models.CASCADE,
        related_name='selections',
        verbose_name=_('Opción seleccionada')
    )
    is_correct = models.BooleanField(
        verbose_name=_('Fue correcta'),
        help_text=_('Indica si la respuesta seleccionada fue correcta')
    )
    points_earned = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Puntos ganados'),
        help_text=_('Puntos obtenidos por esta respuesta')
    )
    answered_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Fecha de respuesta')
    )
    
    class Meta:
        verbose_name = _('Respuesta de usuario')
        verbose_name_plural = _('Respuestas de usuarios')
        ordering = ['answered_at']
        unique_together = ['participation', 'question']
    
    def __str__(self):
        status = "✓" if self.is_correct else "✗"
        return f"{self.participation.user.username} - Q{self.question.id} [{status}]"
    
    def save(self, *args, **kwargs):
        self.is_correct = self.selected_option.is_correct
        self.points_earned = self.question.score if self.is_correct else 0
        super().save(*args, **kwargs)
