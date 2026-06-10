from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.config import Config
from app.database import Database
from app.keyboards import main_menu_keyboard


router = Router(name="common")


WELCOME_TEXT = """
🐾 <b>Добро пожаловать в викторину Московского зоопарка!</b>

Ответь на несколько вопросов, и я определю, какое животное ближе всего тебе по характеру.

В конце ты:
• получишь персональный результат;
• увидишь фотографию животного;
• узнаешь о программе опеки;
• сможешь поделиться результатом с друзьями.

В викторине нет неправильных ответов. Выбирай варианты, которые действительно тебе подходят.
""".strip()


@router.message(Command("start"))
async def start_command(
    message: Message,
    state: FSMContext,
    database: Database,
) -> None:
    await state.clear()

    if message.from_user is not None:
        await database.upsert_user(message.from_user)

    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu_keyboard(),
    )


@router.message(Command("help"))
async def help_command(message: Message) -> None:
    await message.answer(
        """
<b>Как пользоваться ботом</b>

1. Нажми «Узнать своё тотемное животное».
2. Ответь на все вопросы.
3. Получи результат.
4. При желании узнай больше об опеке или свяжись с сотрудником.

Команды:
/start — главное меню
/quiz — начать викторину
/about — программа опеки
/feedback — оставить отзыв
/privacy — конфиденциальность
/cancel — отменить текущее действие

Во время викторины используй кнопки под сообщениями.
""".strip()
    )


@router.message(Command("privacy"))
async def privacy_command(message: Message) -> None:
    await message.answer(
        """
🔐 <b>Конфиденциальность</b>

Бот сохраняет только данные, необходимые для работы:

• Telegram ID;
• имя и username, если они доступны;
• результат викторины;
• добровольно отправленный отзыв.

Бот не запрашивает паспортные данные, адрес, пароль, банковские данные или геолокацию.

Токен бота и доступ к базе данных хранятся в переменных окружения и не публикуются в открытом репозитории.
""".strip()
    )


@router.message(Command("cancel"))
async def cancel_command(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()

    await message.answer(
        "Текущее действие отменено.",
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "action:cancel")
async def cancel_callback(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    await state.clear()
    await callback.answer("Действие отменено")

    if callback.message is not None:
        await callback.message.answer(
            "Ты вернулся в главное меню.",
            reply_markup=main_menu_keyboard(),
        )
