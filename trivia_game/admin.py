"""
Admin configuration for TalaTrivia models.
"""

from django.contrib import admin
from .models import Question, Answer, Trivia, TriviaParticipation, UserAnswer


class AnswerInline(admin.TabularInline):
    """Inline para editar opciones de respuesta dentro de una pregunta."""
    model = Answer
    extra = 4
    min_num = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin para el modelo Question."""
    list_display = ['id', 'text_preview', 'difficulty', 'score', 'is_active', 'created_at']
    list_filter = ['difficulty', 'is_active', 'created_at']
    search_fields = ['text']
    ordering = ['-created_at']
    inlines = [AnswerInline]
    
    def text_preview(self, obj):
        """Muestra una vista previa del texto de la pregunta."""
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Pregunta'


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    """Admin para el modelo Answer"""
    list_display = ['id', 'text', 'question', 'is_correct']
    list_filter = ['is_correct', 'question__difficulty']
    search_fields = ['text', 'question__text']


@admin.register(Trivia)
class TriviaAdmin(admin.ModelAdmin):
    """Admin para el modelo Trivia."""
    list_display = ['id', 'name', 'total_questions', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    filter_horizontal = ['questions', 'assigned_users']
    ordering = ['-created_at']


@admin.register(TriviaParticipation)
class TriviaParticipationAdmin(admin.ModelAdmin):
    """Admin para el modelo TriviaParticipation."""
    list_display = ['id', 'user', 'trivia', 'score',  'started_at' ]
    list_filter = ['trivia', 'started_at']
    search_fields = ['user__username', 'user__email', 'trivia__name']
    readonly_fields = ['started_at']
    ordering = ['-started_at']


@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    """Admin para el modelo UserAnswer."""
    list_display = ['id', 'participation', 'question', 'is_correct', 'points_earned', 'answered_at']
    list_filter = ['is_correct', 'answered_at']
    search_fields = ['participation__user__username', 'question__text']
    readonly_fields = ['is_correct', 'points_earned', 'answered_at']
    ordering = ['-answered_at']
