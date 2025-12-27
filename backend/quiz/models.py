from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    """
    Category modeli savollarni turli bo'limlarga ajratish uchun ishlatiladi
    Masalan: Matematika,Python,Java
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Kategoriya nomi",
        help_text="Kategoriya nomini kirting masalan:Python"
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name="Slug"
    )

    def save(self, *args, **kwargs):
        """Agar slug oldindan belgilanmagan bo'lsa avtomatik yaratadi"""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ['name']


class Question(models.Model):
    """
    Question modeli test savollarini saqlaydi
    Har bir savol biror kategoriyaga tegishli bo'ladi
    """

    class Level(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='questions'
    )
    text = models.TextField(
        verbose_name="Savol matni"
    )
    level = models.CharField(
        max_length=10,
        choices=Level.choices,
        default=Level.EASY,
        verbose_name="Qiyinlik darajasi"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Savol aktivmi?"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan vaqti"
    )

    def __str__(self):
        return f"[{self.category.name} / {self.level}] {self.text[:40]}..."

    class Meta:
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"
        ordering = ['category', '-created_at']


class AnswerOption(models.Model):
    """
    AnswerOption modeli har bir savolga tegishli variantlarni saqlaydi
    Har bir savol bir nechta variantlarga ega bo'ladi
    """
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="options"
    )
    text = models.CharField(
        max_length=255,
        verbose_name="Variant matni"
    )
    is_correct = models.BooleanField(
        default=False,
        verbose_name="Javob to'g'rimi?"
    )

    def __str__(self):
        return f"{self.text} ({'To\'g\'ri' if self.is_correct else 'Notog\'ri'})"

    class Meta:
        verbose_name = "Javob varianti"
        verbose_name_plural = "Javob variantlari"


class TelegramUser(models.Model):
    """
    Telegram Foydalanuvchilar haqida malumot
    """
    telegram_id = models.BigIntegerField(
        unique=True,
        verbose_name="Telegram ID"
    )
    username = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name="Username"
    )
    first_name = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name="Ismi"
    )
    last_name = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name="Familyasi"
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    @property
    def full_name(self):
        if self.first_name or self.last_name:
            return f"{self.first_name or ''} {self.last_name or ''}".strip()
        return self.username or str(self.telegram_id)

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Telegram Foydalanuvchisi"
        verbose_name_plural = "Telegram Foydalanauvchilari"
        ordering = ["-created_at"]


class QuizSession(models.Model):
    """
    QuizSession modeli foydalanuvchining testini yakunlagandan keyingi
    statistikani saqlaydi
    Har bir sessiya kategoriya,daraja,nechta savol va nechta to'g'ri javobdan iborat
    """
    user = models.ForeignKey(
        TelegramUser,
        on_delete=models.CASCADE,
        related_name='quiz_sessions'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="quiz_sessions"
    )
    level = models.CharField(
        max_length=10,
        choices=Question.Level.choices
    )
    total_questions = models.PositiveSmallIntegerField(
        verbose_name="Savollar soni"
    )
    correct_answers = models.PositiveSmallIntegerField(
        verbose_name="Togri javoblar soni"
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Test sessiyasi"
        verbose_name_plural = "Test sessiyalari"
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.user.full_name} - {self.category.name}"
            f"[{self.level} {self.correct_answers}/{self.total_questions}]"  # easy 5/10
        )
