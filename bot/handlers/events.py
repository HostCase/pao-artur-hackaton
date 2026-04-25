from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from bot.api.client import get_recommended_events, attend_event

router = Router()


@router.message(Command("events"))
async def cmd_events(message: Message):
    """Топ-5 мероприятий"""
    try:
        data = await get_recommended_events(limit=5)
    except Exception:
        await message.answer("❌ Не удалось получить мероприятия.")
        return

    items = data.get("items", [])
    if not items:
        await message.answer("Мероприятий пока нет.")
        return

    for event in items:
        reg = event.get("registration") or {}
        days_left = reg.get("daysLeft")
        urgent = f"⏰ *Дедлайн через {days_left} дн!*\n" if days_left and days_left <= 3 else ""

        text = (
            f"{urgent}"
            f"🎯 *{event['title']}*\n"
            f"🏢 {event.get('organizer', '?')}\n"
            f"📋 {event.get('type', '?')} · {event.get('format', '?')}\n"
            f"⭐ Релевантность: {event['score']:.1f}/10"
        )

        kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="Иду ✓", callback_data=f"attend:{event['id']}:going"),
            InlineKeyboardButton(text="Подробнее", callback_data=f"event_detail:{event['id']}")
        ]])

        await message.answer(text, parse_mode="Markdown", reply_markup=kb)


@router.callback_query(F.data.startswith("attend:"))
async def cb_attend(callback: CallbackQuery):
    _, event_id, status = callback.data.split(":")
    try:
        await attend_event(int(event_id), status)
        await callback.answer("✅ Записано!")
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        await callback.answer("❌ Ошибка", show_alert=True)
