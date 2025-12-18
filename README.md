# TalaTrivia 🎮

API RESTful para gestionar un juego de trivia de RRHH.

## Stack Tecnológico

- **Python**: 3.11+
- **Framework**: Django 4.2+ & Django REST Framework
- **Base de datos**: PostgreSQL 15
- **Docker** >= 20.10
- **Docker Compose** >= 2.0

### Levantar el Proyecto

```bash
docker compose up --build

# La aplicación estará disponible en:
# - API: http://localhost:8000/api/
# - Docs: http://localhost:8000/api/docs/
# - Admin: http://localhost:8000/admin/
```

### Comandos Útiles

```bash
# Ejecutar tests con Django test runner
docker compose exec web python manage.py test

# Insertar preguntas ejemplo
docker compose exec web python manage.py import_questions trivia_questions.json

# Ver logs
docker compose logs -f web

# Ejecutar migraciones manualmente
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate

# Crear superusuario
docker compose exec web python manage.py createsuperuser

# Ejecutar shell de Django
docker compose exec web python manage.py shell

# Detener servicios
docker compose down

# Detener y eliminar volúmenes
docker compose down -v
```
