from django.urls import path
from .views import (
    CategoryListAPIView,
    QuestionListAPIview,
    TelegramRegisterAPIView,
    QuizSessionCreateAPIView,
)

urlpatterns = [
    path('quiz/categories/', CategoryListAPIView.as_view(), name='category-list'),  # barcha kategoriyalarni olish
    path('quiz/questions/', QuestionListAPIview.as_view(), name='question-list'),
    path('quiz/session/', QuizSessionCreateAPIView.as_view(), name='session-create'),
    path('telegram/register/', TelegramRegisterAPIView.as_view(), name='telegram-register'),
]
