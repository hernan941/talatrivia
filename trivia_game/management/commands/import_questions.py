"""
Management command para importar preguntas desde un archivo JSON.

Uso:
    python manage.py import_questions [ruta_al_archivo.json]
    
    Si no se proporciona ruta, se usa trivia_questions.json en la raíz del proyecto.
"""

import json
import os
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from trivia_game.models import Question, Answer


class Command(BaseCommand):
    help = 'Importa preguntas y respuestas desde un archivo JSON'

    def add_arguments(self, parser):
        parser.add_argument(
            'json_file',
            nargs='?',
            type=str,
            default='trivia_questions.json',
            help='Ruta al archivo JSON con las preguntas (default: trivia_questions.json)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Elimina todas las preguntas existentes antes de importar'
        )

    def handle(self, *args, **options):
        json_file = options['json_file']
        clear_existing = options['clear']

        # Verificar que el archivo existe
        if not os.path.exists(json_file):
            raise CommandError(f'El archivo "{json_file}" no existe')

        # Leer el archivo JSON
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
        except json.JSONDecodeError as e:
            raise CommandError(f'Error al leer JSON: {e}')
        except Exception as e:
            raise CommandError(f'Error al abrir archivo: {e}')

        # Validar que sea una lista
        if not isinstance(questions_data, list):
            raise CommandError('El JSON debe contener una lista de preguntas')

        self.stdout.write(f'📖 Leyendo {len(questions_data)} preguntas desde {json_file}...')

        # Eliminar preguntas existentes si se solicita
        if clear_existing:
            count = Question.objects.count()
            if count > 0:
                self.stdout.write(self.style.WARNING(
                    f'⚠️  Eliminando {count} preguntas existentes...'
                ))
                Question.objects.all().delete()

        # Importar preguntas en una transacción
        imported_count = 0
        skipped_count = 0
        error_count = 0

        with transaction.atomic():
            for idx, question_data in enumerate(questions_data, 1):
                try:
                    # Validar datos requeridos
                    if 'text' not in question_data:
                        self.stdout.write(self.style.ERROR(
                            f'❌ Pregunta #{idx}: Falta el campo "text"'
                        ))
                        error_count += 1
                        continue

                    if 'answers' not in question_data or not question_data['answers']:
                        self.stdout.write(self.style.ERROR(
                            f'❌ Pregunta #{idx}: Falta el campo "answers" o está vacío'
                        ))
                        error_count += 1
                        continue

                    # Validar que haya al menos una respuesta correcta
                    has_correct = any(
                        answer.get('is_correct', False) 
                        for answer in question_data['answers']
                    )
                    if not has_correct:
                        self.stdout.write(self.style.WARNING(
                            f'⚠️  Pregunta #{idx}: No tiene respuesta correcta marcada'
                        ))
                        skipped_count += 1
                        continue

                    # Crear la pregunta
                    difficulty = question_data.get('difficulty', 'easy')
                    if difficulty not in ['easy', 'medium', 'hard']:
                        self.stdout.write(self.style.WARNING(
                            f'⚠️  Pregunta #{idx}: Dificultad "{difficulty}" no válida, usando "easy"'
                        ))
                        difficulty = 'easy'

                    question = Question.objects.create(
                        text=question_data['text'],
                        difficulty=difficulty,
                        is_active=question_data.get('is_active', True)
                    )

                    # Crear las respuestas
                    answers_created = 0
                    for answer_data in question_data['answers']:
                        if 'text' not in answer_data:
                            self.stdout.write(self.style.WARNING(
                                f'⚠️  Pregunta #{idx}: Respuesta sin texto, omitida'
                            ))
                            continue

                        Answer.objects.create(
                            question=question,
                            text=answer_data['text'],
                            is_correct=answer_data.get('is_correct', False)
                        )
                        answers_created += 1

                    if answers_created == 0:
                        self.stdout.write(self.style.ERROR(
                            f'❌ Pregunta #{idx}: No se crearon respuestas'
                        ))
                        question.delete()
                        error_count += 1
                        continue

                    imported_count += 1
                    
                    # Mostrar progreso cada 10 preguntas
                    if imported_count % 10 == 0:
                        self.stdout.write(f'✅ {imported_count} preguntas importadas...')

                except Exception as e:
                    self.stdout.write(self.style.ERROR(
                        f'❌ Error en pregunta #{idx}: {str(e)}'
                    ))
                    error_count += 1
                    continue

        # Resumen final
        self.stdout.write('\n' + '=' * 60)
        self.stdout.write(self.style.SUCCESS(
            f'✅ Importación completada: {imported_count} preguntas creadas'
        ))
        if skipped_count > 0:
            self.stdout.write(self.style.WARNING(
                f'⚠️  {skipped_count} preguntas omitidas (sin respuesta correcta)'
            ))
        if error_count > 0:
            self.stdout.write(self.style.ERROR(
                f'❌ {error_count} preguntas con errores'
            ))
        
        self.stdout.write('=' * 60)
        
        # Estadísticas por dificultad
        self.stdout.write('\n📊 Estadísticas por dificultad:')
        for difficulty in ['easy', 'medium', 'hard']:
            count = Question.objects.filter(difficulty=difficulty).count()
            difficulty_label = {
                'easy': 'Fácil',
                'medium': 'Medio',
                'hard': 'Difícil'
            }[difficulty]
            self.stdout.write(f'   {difficulty_label}: {count} preguntas')
        
        total_questions = Question.objects.count()
        total_answers = Answer.objects.count()
        self.stdout.write(f'\n📈 Total en base de datos:')
        self.stdout.write(f'   Preguntas: {total_questions}')
        self.stdout.write(f'   Respuestas: {total_answers}')
