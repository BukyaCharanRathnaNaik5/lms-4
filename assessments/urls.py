from django.urls import path
from . import views

urlpatterns = [
    path('course/<int:course_id>/', views.course_quizzes, name='course_quizzes'),
    path('take/<int:quiz_id>/', views.take_quiz, name='take_quiz'),
    path('result/<int:attempt_id>/', views.quiz_result, name='quiz_result'),
]