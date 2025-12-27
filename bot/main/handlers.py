from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from bot.states.quiz import QuizStates
import logging
from typing import Any
from bot.services.api_client import (
    register_user,
    get_categories,
    get_questions,
    create_quiz_session,
)
from bot.buttons.keyboards import (
    build_category_keyboard,
    build_level_keyboard,
    build_question_keyboard,
)
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

logger = logging.getLogger(__name__)
my_router = Router(name=__name__)


async def send_next_question(message: Message, state: FSMContext):
    """
    Keyingi sovolni yuboradi yoki savollar tugasa natijani qaytaradi
    """
    data = await state.get_data()
    questions = data.get('questions', [])  # savollar ro'yxati
    current_position = data.get('current_position', 0)  # savol indexi qaysi savolga keldik
    correct_count = data.get('correct_count', 0)  # togri javoblar soni
    full_name = data.get('full_name', "Foydalanuvchi")
    telegram_id: int = data.get('telegram_id', 0)
    category_slug: str = data.get('category_slug', "")
    level = data.get('level', "")
    print(data)
    total = len(questions)

    if not questions or not isinstance(questions, list):
        await message.answer("Xatolik savol topilmadi")
        await state.clear()
        return

    if current_position >= total:
        score_text = (
            f"{full_name} siz {total} ta savoldan"
            f"{correct_count} ta to'g'ri topdingiz\n"
            f"umumiy ball: {correct_count}"
        )
        await message.answer("Quiz tugadi\n" + score_text)

        try:
            if telegram_id and category_slug and level:
                await create_quiz_session(
                    telegram_id=telegram_id,
                    category_slug=category_slug,
                    level=level,
                    total_questions=total,
                    correct_answers=correct_count
                )
        except Exception as e:
            logger.exception("Quiz session yaratishda xatolik", e)

        await state.clear()
        return

    question = questions[current_position]
    text = f"? Savol {current_position + 1}/{total}\n\n{question['text']}"

    kb = build_question_keyboard(current_position, question)
    await message.answer(text, reply_markup=kb)


@my_router.message(CommandStart())
async def command_start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    await message.answer(
        "Assalomu aleykum Test botimizga xush kelibsiz"
    )
    try:
        registered = await register_user(
            telegram_id=user.id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name
        )
    except Exception as e:
        logger.exception("registratsiyada xatolik", e)
        await message.answer("Registratsiyada xatolik yuzaga keldi")
        return

    full_name = (
            registered.get("full_name") or user.full_name or user.first_name or "foydalanuvchi"
    )

    is_new = registered.get("is_new", False)
    await state.update_data(telegram_id=user.id, full_name=full_name)

    if is_new:
        await message.answer(f"Royxatdan otdingiz")
    else:
        await message.answer(f"Qaytib kelganingizdan xursandmiz")

    try:
        categories = await get_categories()
    except Exception as e:
        logging.exception("Kategoriyalarni olish da xatolik", e)
        await message.answer(f"Kategoriyalar xozircha yoq")
        return

    if not categories:
        await message.answer("Kategoriyalar mavjud emas")
        return

    kb = build_category_keyboard(categories)
    await state.set_state(QuizStates.choosing_category)
    await message.answer("Qaysi fandan test ishlamoqchisz?", reply_markup=kb)


@my_router.callback_query(F.data.startswith("cat:"))
async def category_chosen(callback: CallbackQuery, state: FSMContext):
    """
    Kategoriya tanlanganda chaqiriladi: Masalan(cat:python)
    """
    data = callback.data or ""
    # [cat,python] --> python
    _, slug = data.split(":", 1)
    await state.update_data(category_slug=slug)
    kb = build_level_keyboard()
    await state.set_state(QuizStates.choosing_level)
    await callback.message.answer(f"Kategoriya tanlandi:{slug}\nQiyinlik darajasini belgilang", reply_markup=kb)
    await callback.answer()


@my_router.callback_query(F.data.startswith("lvl:"))
async def level_chosen(callback: CallbackQuery, state: FSMContext):
    data = callback.data or ""
    # [lvl,easy] --> easy
    _, level = data.split(":", 1)

    fsm_data = await state.get_data()
    category_slug = fsm_data.get('category_slug')

    if not category_slug:
        await callback.answer("Avval kategoriya tanlang", show_alert=True)
        return
    await callback.answer("Savollar yuklanmoqda.....")
    try:
        questions = await get_questions(category_slug, level, 10)
    except Exception as e:
        logger.exception("Savollarni olishda xatolik", e)
        await callback.message.answer("savollarni yuklashda xatolik")
        await state.clear()
        return
    if not questions:
        await callback.message.answer("Bu kategoriya va level boyicha savollar topilmadi")
        await state.clear()
        return
    await state.update_data(
        level=level,
        questions=questions,
        current_position=0,
        correct_count=0,
        total_questions=len(questions)
    )
    await state.set_state(QuizStates.in_quiz)
    await callback.message.answer(
        f"kategoriya: {category_slug}\n"
        f"level: {level}\n"
        f"savollar soni: {len(questions)}\n"
        f"Har bir togri javob uchun 1 ball beriladi\n"
    )

    await send_next_question(callback.message, state)


@my_router.callback_query(F.data.startswith("ans:"))
async def answer_chosen(callback: CallbackQuery, state: FSMContext):
    """
    Javob tanlanganda ans:question_index:option_index
    """
    state_name = await state.get_state()
    if state_name != QuizStates.in_quiz.state:
        await callback.answer("Xozir test jarayonida emassiz /start ni bosib qayta boshlang", show_alert=True)
        return
    try:
        _, q_index_str, opt_index_str = (callback.data or "").split(":")
        q_index = int(q_index_str)  # savol index
        opt_index = int(opt_index_str)  # variant index
    except (ValueError, IndexError):
        await callback.answer("xatolik", show_alert=True)
        return
    data = await state.get_data()
    questions = data.get("questions", [])
    stored_index = data.get("current_position", 0)
    correct_count = data.get('correct_count', 0)

    if q_index != stored_index:
        await callback.answer("Bu savolga allaqachon javob berilgan", show_alert=True)
        return

    if q_index >= len(questions):
        await callback.answer("savol toplmadi", show_alert=True)
        return
    question = questions[q_index]
    options = question['options']

    if opt_index >= len(options):
        await callback.answer("Notogri variant", show_alert=True)
    chosen = options[opt_index]
    is_correct = chosen.get('is_correct', False)

    if is_correct:
        correct_count += 1
        await callback.answer("Togri javob berdingiz", show_alert=True)
    else:
        correct_option = next((o for o in options if o.get('is_correct')), None)
        correct_text = correct_option['text'] if correct_option else "Aniqlanmadi"
        await callback.answer("Notogri", show_alert=True)
        await callback.message.answer(f"Togri javob:{correct_text}")

    next_index = stored_index + 1

    await state.update_data(correct_count=correct_count, current_position=next_index)
    await send_next_question(callback.message, state)
