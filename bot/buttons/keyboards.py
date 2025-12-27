from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

LEVELS = [
    ('easy', 'Easy'),
    ('medium', 'Medium'),
    ('hard', 'Hard'),
]


def build_category_keyboard(categories):
    keyboard = [
        [
            InlineKeyboardButton(text=cat['name'], callback_data=f"cat:{cat['slug']}")
        ]
        for cat in categories
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def build_level_keyboard():
    keyboard = [
        [
            InlineKeyboardButton(text=label, callback_data=f"lvl:{value}")
        ]
        for value, label in LEVELS
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def build_question_keyboard(question_index, question):
    buttons: list[list[InlineKeyboardButton]] = []
    for idx, option in enumerate(question['options']):
        buttons.append(
            [
                InlineKeyboardButton(text=option['text'], callback_data=f"ans:{question_index}:{idx}", )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=buttons)
