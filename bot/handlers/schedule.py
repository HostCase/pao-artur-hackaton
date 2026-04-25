from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from bot.api.client import get_today_schedule

router = Router()


@router.message(Command("today"))
async def cmd_today(message: Message):
    """Расписание на сегодня"""
    # TODO: брать группу из БД по telegram_id
    group = "0304"

    try:
        data = await get_today_schedule(group)
    except Exception:
        await message.answer("❌ Не удалось получить расписание. Попробуй позже.")
        return

    lessons = data.get("lessons", [])

    if not lessons:
        await message.answer("🎉 Сегодня пар нет!")
        return

    departure = data.get("departure")
    lines = []

    if departure:
        lines.append(f"🚌 *Выходи в {departure['leaveAt']}* (в пути ~{departure['durationMin']} мин)\n")

    for lesson in lessons:
        building = lesson.get("building", {}) or {}
        lines.append(
            f"⏰ *{lesson['timeStart']}–{lesson['timeEnd']}*\n"
            f"   {lesson['subject']}"
            + (f" ({lesson['type']})" if lesson.get("type") else "")
            + f"\n   📍 {building.get('name', '?')} · ауд. {lesson.get('room', '?')}"
            + (f"\n   👤 {lesson['teacher']}" if lesson.get("teacher") else "")
        )
        if lesson.get("transitionFromPrev"):
            tr = lesson["transitionFromPrev"]
            warn = f" ⚠️ {tr['warning']}" if tr.get("warning") else ""
            lines[-1] += f"\n   🚶 Переход {tr['durationMin']} мин{warn}"

    await message.answer("\n\n".join(lines), parse_mode="Markdown")
