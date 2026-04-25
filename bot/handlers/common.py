from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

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
        parse_mode="Markdown"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "*Доступные команды:*\n\n"
        "/today — расписание сегодня + время выхода\n"
        "/events — топ-5 релевантных мероприятий\n"
        "/notify\\_on — подписаться на уведомления\n"
        "/notify\\_off — отписаться",
        parse_mode="Markdown"
    )


@router.message(Command("notify_on"))
async def cmd_notify_on(message: Message):
    # TODO: POST /api/v1/schedule/subscribe с telegram channel
    await message.answer("🔔 Уведомления включены! Я напомню когда выходить.")


@router.message(Command("notify_off"))
async def cmd_notify_off(message: Message):
    await message.answer("🔕 Уведомления выключены.")
