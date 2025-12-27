import httpx
from bot.config import API_BASE_URL


async def register_user(telegram_id: int, username: str | None, first_name: str | None, last_name: str | None):
    """Foydalanuvchini Ro'yxatdan o'tkazish"""
    payload = {
        'telegram_id': telegram_id,
        'username': username,
        'first_name': first_name,
        'last_name': last_name,
    }
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        resp = await client.post('telegram/register/', json=payload)
        resp.raise_for_status()
        return resp.json()


async def get_categories():
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        resp = await client.get('quiz/categories/')
        resp.raise_for_status()
        return resp.json()


async def get_questions(category_slug, level, limit):
    params = {'category': category_slug, 'level': level, 'limit': limit}
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        resp = await client.get('quiz/questions/', params=params)
        if resp.status_code == 404:
            return []
        else:
            resp.raise_for_status()
            return resp.json()


async def create_quiz_session(telegram_id, category_slug, level, total_questions, correct_answers):
    payload = {
        'telegram_id': telegram_id,
        'category_slug': category_slug,
        'level': level,
        'total_questions': total_questions,
        'correct_answers': correct_answers,
    }
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        resp = await client.post('quiz/session/', json=payload)
        if resp.status_code not in (200, 201):
            return None
        return resp.json()
