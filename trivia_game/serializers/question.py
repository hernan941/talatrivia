from rest_framework import serializers
from ..models import Question, Answer

class AnswerSerializer(serializers.ModelSerializer):
    class Meta: #type: ignore
        model = Answer
        fields = ['id','text','is_correct','created_at']
        read_only_fields = ['created_at']

class QuestionSerializer(serializers.ModelSerializer):
    answer_options = AnswerSerializer(many=True)
    class Meta: #type: ignore
        model = Question
        fields = ['id','text','difficulty','score','answer_options','is_active','created_at','updated_at']
        read_only_fields=['created_at','updated_at']

    def create(self, validated_data):
        options_data = validated_data.pop('answer_options')

        question = Question.objects.create(**validated_data)

        for option_data in options_data:
            Answer.objects.create(question=question, **option_data)

        return question

    def update(self, instance, validated_data):
        options_data = validated_data.pop('answer_options', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if options_data is not None:
            instance.answer_options.all().delete()
            for option_data in options_data:
                Answer.objects.create(question=instance, **option_data)

        return instance


class PlayerOptionSerializer(serializers.ModelSerializer):
    class Meta: #type: ignore
        model = Answer
        fields = ['id', 'text'] 

class PlayerQuestionSerializer(serializers.ModelSerializer):
    options = PlayerOptionSerializer(many=True, read_only=True, source="answer_options")

    class Meta: #type: ignore
        model = Question
        fields = ['id', 'text', 'options']
