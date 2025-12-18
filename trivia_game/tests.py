from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Question, Answer, Trivia, TriviaParticipation, TriviaQuestion
from .serializers import PlayerQuestionSerializer, UserAnswerSerializer

User = get_user_model()

class SecurityTest(TestCase):
    def setUp(self):
        self.question = Question.objects.create(
            text="¿Capital de Chile?", 
            difficulty=Question.Difficulty.EASY
        )
        self.option_correct = Answer.objects.create(
            question=self.question, 
            text="Santiago", 
            is_correct=True
        )
        self.option_wrong = Answer.objects.create(
            question=self.question, 
            text="Montevideo", 
            is_correct=False
        )

    def test_player_cannot_see_is_correct_field(self):
        """
        Verifica que el serializer del jugador EXCLUYE el campo 'is_correct'
        para cumplir con el requerimiento de no facilitar la respuesta.
        """
        serializer = PlayerQuestionSerializer(self.question)
        data = serializer.data
        
        self.assertTrue(len(data['options']) > 0)
        
        first_option = data['options'][0]
        
        self.assertNotIn('is_correct', first_option, "¡ERROR DE SEGURIDAD! Se está filtrando la respuesta correcta.")
        
        self.assertNotIn('difficulty', data, "Se está mostrando la dificultad al usuario.")


class BusinessLogicTest(TestCase):
    """Test 2: Lógica de Negocio (Cálculo de Puntajes)"""
    
    def setUp(self):
        # Crear usuario
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Crear trivia
        self.trivia = Trivia.objects.create(
            name='Test Trivia',
            description='Trivia de prueba',
            created_by=self.user
        )
        
        # Crear participación
        self.participation = TriviaParticipation.objects.create(
            user=self.user,
            trivia=self.trivia
        )
        
        # Crear preguntas de diferentes dificultades
        self.question_easy = Question.objects.create(
            text="Pregunta fácil",
            difficulty=Question.Difficulty.EASY
        )
        self.question_medium = Question.objects.create(
            text="Pregunta media",
            difficulty=Question.Difficulty.MEDIUM
        )
        self.question_hard = Question.objects.create(
            text="Pregunta difícil",
            difficulty=Question.Difficulty.HARD
        )
        
        # Crear opciones para cada pregunta
        self.correct_answer_easy = Answer.objects.create(
            question=self.question_easy,
            text="Respuesta correcta fácil",
            is_correct=True
        )
        self.wrong_answer_easy = Answer.objects.create(
            question=self.question_easy,
            text="Respuesta incorrecta fácil",
            is_correct=False
        )
        
        self.correct_answer_medium = Answer.objects.create(
            question=self.question_medium,
            text="Respuesta correcta media",
            is_correct=True
        )
        self.wrong_answer_medium = Answer.objects.create(
            question=self.question_medium,
            text="Respuesta incorrecta media",
            is_correct=False
        )
        
        self.correct_answer_hard = Answer.objects.create(
            question=self.question_hard,
            text="Respuesta correcta difícil",
            is_correct=True
        )
        self.wrong_answer_hard = Answer.objects.create(
            question=self.question_hard,
            text="Respuesta incorrecta difícil",
            is_correct=False
        )
        
        # Agregar preguntas a la trivia
        TriviaQuestion.objects.create(trivia=self.trivia, question=self.question_easy, order=1)
        TriviaQuestion.objects.create(trivia=self.trivia, question=self.question_medium, order=2)
        TriviaQuestion.objects.create(trivia=self.trivia, question=self.question_hard, order=3)

    def test_correct_answer_easy_question(self):
        """Caso A: Responder correctamente una pregunta 'fácil' -> score=1"""
        data = {
            'question_id': self.question_easy.id,
            'selected_option_id': self.correct_answer_easy.id
        }
        
        serializer = UserAnswerSerializer(
            data=data,
            context={'participation': self.participation}
        )
        
        self.assertTrue(serializer.is_valid())
        user_answer = serializer.save(participation=self.participation)
        
        self.assertTrue(user_answer.is_correct)
        self.assertEqual(user_answer.points_earned, 1)

    def test_correct_answer_medium_question(self):
        """Caso B: Responder correctamente una pregunta 'medio' -> score=2"""
        data = {
            'question_id': self.question_medium.id,
            'selected_option_id': self.correct_answer_medium.id
        }
        
        serializer = UserAnswerSerializer(
            data=data,
            context={'participation': self.participation}
        )
        
        self.assertTrue(serializer.is_valid())
        user_answer = serializer.save(participation=self.participation)
        
        self.assertTrue(user_answer.is_correct)
        self.assertEqual(user_answer.points_earned, 2)

    def test_correct_answer_hard_question(self):
        """Caso C: Responder correctamente una pregunta 'difícil' -> score=3"""
        data = {
            'question_id': self.question_hard.id,
            'selected_option_id': self.correct_answer_hard.id
        }
        
        serializer = UserAnswerSerializer(
            data=data,
            context={'participation': self.participation}
        )
        
        self.assertTrue(serializer.is_valid())
        user_answer = serializer.save(participation=self.participation)
        
        self.assertTrue(user_answer.is_correct)
        self.assertEqual(user_answer.points_earned, 3)

    def test_incorrect_answer_any_difficulty(self):
        """Caso D: Responder incorrectamente (cualquier dificultad) -> score=0"""
        # Probamos con pregunta fácil incorrecta
        data = {
            'question_id': self.question_easy.id,
            'selected_option_id': self.wrong_answer_easy.id
        }
        
        serializer = UserAnswerSerializer(
            data=data,
            context={'participation': self.participation}
        )
        
        self.assertTrue(serializer.is_valid())
        user_answer = serializer.save(participation=self.participation)
        
        self.assertFalse(user_answer.is_correct)
        self.assertEqual(user_answer.points_earned, 0)
