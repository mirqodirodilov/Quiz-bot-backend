from django.contrib import admin
from .models import Category, Question, AnswerOption, TelegramUser, QuizSession


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 4
    max_num = 4


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'category', 'level', 'is_active', 'created_at')
    list_filter = ('category', 'level', 'is_active')
    search_fields = ('text',)
    inlines = [AnswerOptionInline]


@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ('telegram_id', 'username', 'full_name', 'created_at')
    search_fields = ('telegram_id', 'username', 'full_name', 'last_name')


@admin.register(QuizSession)
class QuizSessionAdmin(admin.ModelAdmin):
    list_display = ("user", 'category', "level", "correct_answers", "total_questions", 'created_at')
    list_filter = ('category', 'level', 'created_at')
