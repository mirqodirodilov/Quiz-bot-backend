from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.request import Request
from .models import *
from .serializers import *
from rest_framework.views import APIView


class CategoryListAPIView(generics.ListAPIView):
    """Category nomlarini ro'yxatini qaytaradi"""
    queryset = Category.objects.order_by('name')
    serializer_class = CategorySerializer


class QuestionListAPIview(generics.ListAPIView):
    """GET api/v1/questions/?category=python&level=easy&limit=5"""
    serializer_class = QuestionSerializer

    def get_queryset(self):
        request: Request = self.request
        qs = Question.objects.filter(is_active=True).prefetch_related('options', 'category')
        category_slug = request.query_params.get('category')
        level = request.query_params.get('level')
        limit = request.query_params.get('limit')

        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        if level:
            qs = qs.filter(level=level)
        qs = qs.order_by('?')
        if limit:
            try:
                limit = int(limit)
                qs = qs[:limit]
            except ValueError:
                pass
        return qs

    def list(self, request, *args, **kwargs):
        """
        Queryset bosh bolsa 404 qaytaradi
        aks xolda serializer json response qayatradi
        """
        queryset = self.get_queryset()
        if not queryset.exists():
            return Response(
                {'detail': "Bu kategoriya va level boyicha savollar mavjud emas"}
            )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class TelegramRegisterAPIView(APIView):
    """
    POST api/v1/telegram/register
    Agar foydalanuvchi mavjud bolsa yaratdi
    Aks xolda malumotlarni update qiladi

    {
    'telegram_id':122345,
    'username':'username',
    'first_name':'first_name',
    'last_name':'last_name',
    }
    """

    def post(self, request: Request):
        data = request.data
        telegram_id = data.get('telegram_id')

        if telegram_id is None:
            return Response(
                {"detail": "Telegram ID bolishi shart!"}, status=status.HTTP_400_BAD_REQUEST
            )
        try:
            telegram_id = int(telegram_id)
        except (TypeError, ValueError):
            return Response(
                {'detail': "TelegramID notogri formatda"}, status=status.HTTP_400_BAD_REQUEST
            )
        defaults = {
            "username": data.get('username'),
            "first_name": data.get('first_name'),
            "last_name": data.get('last_name'),
        }
        user, created = TelegramUser.objects.update_or_create(
            telegram_id=telegram_id,
            defaults=defaults
        )
        serializer = TelegramUserSerializer(user)
        resp = serializer.data
        # {"is_new":True}
        resp['is_new'] = created
        return Response(resp, status=status.HTTP_200_OK)


class QuizSessionCreateAPIView(APIView):
    def post(self, request: Request):
        serializer = QuizSessionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        session: QuizSession = serializer.save()
        output = QuizSessionSerializer(session)
        return Response(output.data, status=status.HTTP_201_CREATED)
