from rest_framework import serializers

from .question import PlayerQuestionSerializer
from ..models import Question, Trivia, TriviaParticipation, TriviaQuestion, User

class TriviaQuestionSerializer(serializers.ModelSerializer):
    """Serializer para la tabla intermedia TriviaQuestion."""
    question_id = serializers.PrimaryKeyRelatedField(
        source='question',
        queryset=Question.objects.filter(is_active=True)
    )
    
    class Meta: #type: ignore
        model = TriviaQuestion
        fields = ['question_id', 'order']

class TriviaSerializer(serializers.ModelSerializer):
    """Serializer para crear y gestionar trivias."""
    trivia_questions = TriviaQuestionSerializer(many=True, write_only=True)
    invited_users = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.all(),
        required=False,
        write_only=True,
        help_text="IDs de usuarios a invitar a la trivia"
    )
    created_by = serializers.ReadOnlyField(source='created_by.username')
    
    class Meta: #type: ignore
        model = Trivia
        fields = [
            'id', 'name', 'description', 'trivia_questions', 'invited_users',
            'is_active', 
            'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def create(self, validated_data):
        trivia_questions_data = validated_data.pop('trivia_questions')
        invited_users = validated_data.pop('invited_users', [])
        trivia = Trivia.objects.create(**validated_data)
        
        for index, tq_data in enumerate(trivia_questions_data):
            order = tq_data.get('order', index)
            TriviaQuestion.objects.create(
                trivia=trivia,
                question=tq_data['question'],
                order=order
            )
        
        for user in invited_users:
            TriviaParticipation.objects.create(
                trivia=trivia,
                user=user
            )
        
        return trivia
    
    def update(self, instance, validated_data):
        trivia_questions_data = validated_data.pop('trivia_questions', None)
        invited_users = validated_data.pop('invited_users', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if trivia_questions_data is not None:
            instance.trivia_questions.all().delete()
            for index, tq_data in enumerate(trivia_questions_data):
                order = tq_data.get('order', index)
                TriviaQuestion.objects.create(
                    trivia=instance,
                    question=tq_data['question'],
                    order=order
                )
        
        if invited_users is not None:
            # instance.participations.filter(completed_at__isnull=True).delete()
            for user in invited_users:
                TriviaParticipation.objects.get_or_create(
                    trivia=instance,
                    user=user
                )
        
        return instance


class TriviaDetailSerializer(serializers.ModelSerializer):
    questions = serializers.SerializerMethodField()
    created_by = serializers.StringRelatedField()
    participants = serializers.SerializerMethodField()
    
    class Meta: #type: ignore
        model = Trivia
        fields = [
            'id', 'name', 'description', 'questions', 'participants',
            'is_active', 
            'created_by', 'created_at', 'updated_at'
        ]
    
    def get_questions(self, obj):
        """Retorna preguntas ordenadas según TriviaQuestion.order"""
        trivia_questions = obj.trivia_questions.select_related('question').order_by('order')

        return PlayerQuestionSerializer(
            [tq.question for tq in trivia_questions],
            many=True
        ).data

    def get_participants(self, obj):
        """Retorna solo los usernames de los participantes"""
        return obj.participations.select_related('user').values_list('user__username', flat=True)
