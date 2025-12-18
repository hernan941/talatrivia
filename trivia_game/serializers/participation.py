from rest_framework import serializers
from ..models import Question, Answer, TriviaParticipation, UserAnswer

class UserAnswerSerializer(serializers.ModelSerializer):
    question_id = serializers.PrimaryKeyRelatedField(queryset=Question.objects.all(), source='question')

    selected_option_id = serializers.PrimaryKeyRelatedField(queryset=Answer.objects.all(), source='selected_option')

    class Meta: # type: ignore
        model = UserAnswer
        fields = ['id','question_id','selected_option_id','is_correct','points_earned']
        read_only_fields = ['is_correct','points_earned']


    def validate(self, attrs):
        participation = self.context.get('participation')
        question = attrs['question']

        if participation is None:
            raise serializers.ValidationError(
                'No se encontró la participación en el contexto'
            )

        if not participation.trivia.trivia_questions.filter(question=question).exists():
            raise serializers.ValidationError(
                'Esta pregunta no pertenece a la trivia actual'
            )
        
        if UserAnswer.objects.filter(
            participation=participation, 
            question=question
        ).exists():
            raise serializers.ValidationError(
                'Ya has respondido esta pregunta'
            )
        return attrs

    def create(self, validated_data):
        question = validated_data['question']
        selected_option = validated_data['selected_option']
        
        is_correct = selected_option.is_correct
        
        score = question.score if is_correct else 0
        
        return UserAnswer.objects.create(
            is_correct=is_correct,
            points_earned=score,
            **validated_data
        )


class TriviaRankingSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username')
    email = serializers.EmailField(source='user.email')
    total_score = serializers.IntegerField()
    position = serializers.SerializerMethodField()
    
    class Meta: #type: ignore
        model = TriviaParticipation
        fields = ['position', 'username', 'email', 'total_score', 'started_at']
    
    def get_position(self, obj):
        participations = self.context.get('participations_list', [])

        print("PArti", participations)
        try:
            return participations.index(obj) + 1
        except ValueError:
            return None
