from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from quiz.models import Category, Question, AnswerOption


class HomeView(View):
    def get(self, request):
        categories = Category.objects.order_by('name')
        levels = Question.Level.choices
        context = {
            "categories": categories,
            "levels": levels
        }
        return render(request, 'web/home.html', context)


class QuizStartView(View):
    def post(self, request):
        category_slug = request.POST.get('category')
        level = request.POST.get('level')
        print(category_slug, level)
        if not category_slug or not level:
            messages.error(request, "Kategoriya va qiyinlik darajsini tanlang")
            return redirect('web:home')

        try:
            category = Category.objects.get(slug=category_slug)
        except Category.DoesNotExist:
            messages.error(request, "Bunday kategoriya topilmadi")
            return redirect("web:home")

        questions_qs = (
            Question.objects.filter(category=category, level=level, is_active=True).order_by("?")
        )
        if not questions_qs:
            messages.error(
                request, "Bu kategoriya levelga mos savollar topilmadi"
            )

        request.session['quiz'] = {
            'category_slug': category_slug,
            'category_name': category.name,
            "level": level,
            "question_ids": [q.id for q in questions_qs],
            "current_index": 0,
            "correct_count": 0,
        }
        request.session.modified = True
        return redirect("questions")


class QuizQuestionView(View):
    """
    Get -> savollarni olish uchun
    POST -> javobni tekshiradi natijani update qiladi va keyingi savolga o'tadi
    """
    template_name = "web/questions.html"

    def get_quiz_data(self, request):
        return request.session.get('quiz')

    def get(self, request):
        data = self.get_quiz_data(request)
        if not data:
            messages.info(request, "Avval testni boshlang")
            return redirect("web:home")
        question_ids = data['question_ids']
        idx = data['current_index']

        if idx >= len(question_ids):
            return redirect("web:result")

        question = Question.objects.prefetch_related("options").get(id=question_ids[idx])

        context = {
            "category_name": data['category_name'],
            "level": data['level'],
            'current_index': idx,
            'total': len(question_ids),
            'question': question
        }
        return render(request, self.template_name, context)

    def post(self, request):
        data = self.get_quiz_data(request)
        if not data:
            messages.info(request, "Avval testni boshlang")
            return redirect("web:home")

        question_ids = data['question_ids']
        idx = data['current_index']

        if idx >= len(question_ids):
            return redirect("web:result")

        question = Question.objects.prefetch_related('options').get(id=question_ids[idx])

        select_option_id = request.POST.get('option')
        if not select_option_id:
            messages.error(request, "Variantlardan birini tanlang")
            return redirect("web:questions")

        try:
            selected = question.options.get(id=select_option_id)
        except AnswerOption.DoesNotExist:
            messages.error(request, "Bunday variant topilmadi")
            return redirect("web:questions")

        if selected.is_correct:
            data['correct_count'] += 1
            messages.success(request, "Togri javob")
        else:
            correct_option = question.options.filter(is_correct=True).first()
            if correct_option:
                messages.error(
                    request, f"Notogri javobni belgiladingiz\nTogri javob:{correct_option.text}"
                )
        data['current_index'] += 1
        request.session['quiz'] = data
        request.session.modified = True

        if data['current_index'] >= len(question_ids):
            return redirect("result")
        return redirect("questions")


class QuizResultView(View):
    """
    Yakuniy natija
    """
    template_name = 'web/result.html'

    def get(self, request):
        data = request.session.get('quiz')
        if not data:
            messages.info(request, "Avval testni boshlang")
            return redirect('home')
        total = len(data['question_ids'])
        correct = data['correct_count']
        percent = round(correct / total * 100) if total else 0

        context = {
            "category_name": data['category_name'],
            "level": data['level'],
            'total': total,
            'correct': correct,
            'percent': percent
        }
        request.session.pop('quiz', None)
        request.session.modified = True
        return render(request, self.template_name, context)
