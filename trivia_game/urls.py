from django.urls import path, include
from rest_framework import routers

from trivia_game.views import QuestionViewSet, TriviaViewSet, UserViewSet

router = routers.DefaultRouter()

router.register(r'trivias', TriviaViewSet)
router.register('users', UserViewSet, basename="user")
router.register(r'questions', QuestionViewSet, basename="questions")


app_name = 'trivia_game'

urlpatterns = [
    path('', include(router.urls)),
]
