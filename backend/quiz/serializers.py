from rest_framework import serializers
from .models import (
    Category,
    Question,
    AnswerOption,
    TelegramUser,
    QuizSession,
)


class CategorySerializer(serializers.ModelSerializer):
    """
    Category modelini API orqali chiqarish uchun serializer
    """

    class Meta:
        model = Category
        fields = ('id', 'name', 'slug')


class AnswerOptionSerializer(serializers.ModelSerializer):
    """Javob variantlari serializer"""

    class Meta:
        model = AnswerOption
        fields = ('id', 'text', 'is_correct')


class QuestionSerializer(serializers.ModelSerializer):
    options = AnswerOptionSerializer(many=True, read_only=True)
    category = serializers.SlugRelatedField(slug_field='slug', read_only=True)

    class Meta:
        model = Question
        fields = ('id', 'text', 'level', 'category', 'options')


class TelegramUserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = TelegramUser
        fields = ('id', 'telegram_id', 'username', 'first_name', 'last_name', 'full_name')


class QuizSessionSerializer(serializers.ModelSerializer):
    user = TelegramUserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = QuizSession
        fields = '__all__'


class QuizSessionCreateSerializer(serializers.Serializer):
    telegram_id = serializers.IntegerField()
    category_slug = serializers.SlugField()
    level = serializers.ChoiceField(choices=Question.Level.choices)
    total_questions = serializers.IntegerField(min_value=1)
    correct_answers = serializers.IntegerField(min_value=0)

    def validate(self, attrs):
        """
        correct_answer total_questions dan katta bo'lmasligi kerak
        """
        if attrs['correct_answers'] > attrs['total_questions']:
            raise serializers.ValidationError(
                'correct_answers total_questions dan katta bolmasligi kerak'
            )
        return attrs

    def create(self, validated_data):
        """Telegram User categoriya asosida quizsession yaratadi va qaytaradi"""
        user = TelegramUser.objects.get(telegram_id=validated_data['telegram_id'])
        category = Category.objects.get(slug=validated_data['category_slug'])
        session = QuizSession.objects.create(
            user=user,
            category=category,
            level=validated_data['level'],
            total_questions=validated_data['total_questions'],
            correct_answers=validated_data['correct_answers'],
        )
        return session
