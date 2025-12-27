from aiogram.fsm.state import StatesGroup, State


class QuizStates(StatesGroup):
    choosing_category = State()
    choosing_level = State()
    in_quiz = State()
