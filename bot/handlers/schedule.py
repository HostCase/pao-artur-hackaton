from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from bot.api.client import get_today_schedule

router = Router()


@router.message(Command("today"))
async def cmd_today(message: Message):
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

    lines: list[str] = []

    departure = data.get("departure")
    if departure:
        lines.append(
            f"🚌 *Выходи в {departure['leave_at']}*"
            f" (в пути ~{departure['duration_min']} мин)\n"
        )

    for lesson in lessons:
        building = lesson.get("building") or {}

        line = (
            f"⏰ *{lesson['time_start']}–{lesson['time_end']}*\n"
            f"   {lesson['subject']}"
        )
        if lesson.get("type"):
            line += f" ({lesson['type']})"
        line += f"\n   📍 {building.get('name', '?')} · ауд. {lesson.get('room', '?')}"
        if lesson.get("teacher"):
            line += f"\n   👤 {lesson['teacher']}"

        tr = lesson.get("transition_from_prev")
        if tr:
            warn = f" ⚠️ {tr['warning']}" if tr.get("warning") else ""
            line += f"\n   🚶 Переход {tr['duration_min']} мин{warn}"

        lines.append(line)

    await message.answer("\n\n".join(lines), parse_mode="Markdown")
