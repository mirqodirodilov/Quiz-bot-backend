from django.urls import path
from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name='home'),
    path('quiz/start/', views.QuizStartView.as_view(), name='quiz-start'),
    path('quiz/question/', views.QuizQuestionView.as_view(), name='questions'),
    path('quiz/result/', views.QuizResultView.as_view(), name='result'),
]
