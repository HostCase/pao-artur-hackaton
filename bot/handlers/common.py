from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from bot.api.client import subscribe_notifications

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "👋 Привет! Я *Студент СПб* — твой личный ассистент.\n\n"
        "Команды:\n"
        "/today — расписание на сегодня\n"
        "/events — мероприятия по специальности\n"
        "/notify\\_on — включить пуши\n"
        "/help — помощь",
        parse_mode="Markdown",
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "*Доступные команды:*\n\n"
        "/today — расписание сегодня + время выхода\n"
        "/events — топ-5 релевантных мероприятий\n"
        "/notify\\_on — подписаться на уведомления\n"
        "/notify\\_off — отписаться",
        parse_mode="Markdown",
    )


@router.message(Command("notify_on"))
async def cmd_notify_on(message: Message):
    try:
        await subscribe_notifications(
            telegram_id=message.from_user.id,
            notify_departure=True,
            notify_changes=True,
        )
        await message.answer(
            "🔔 *Уведомления включены!*\n"
            "Напомню когда выходить и сообщу об изменениях в расписании.",
            parse_mode="Markdown",
        )
    except Exception:
        await message.answer("❌ Не удалось включить уведомления. Попробуй позже.")


@router.message(Command("notify_off"))
async def cmd_notify_off(message: Message):
    try:
        await subscribe_notifications(
            telegram_id=message.from_user.id,
            notify_departure=False,
            notify_changes=False,
        )
        await message.answer("🔕 Уведомления выключены.")
    except Exception:
        await message.answer("❌ Не удалось отключить уведомления. Попробуй позже.")
