import asyncio
import logging
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, PreCheckoutQuery, WebAppInfo
import aiosqlite
from app.config import settings
from app.database.queries import add_judge_spheres, get_or_create_user, unlock_skin

logger = logging.getLogger("angel_demon.bot")

bot_router = Router()
bot = Bot(token=settings.BOT_TOKEN) if settings.BOT_TOKEN else None
dp = Dispatcher()


@bot_router.message(CommandStart())
async def cmd_start(message: Message):
    webapp_url = settings.WEBAPP_URL or "https://angel-demon.duckdns.org"
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⚡️ Рассудить дилемму",
                    web_app=WebAppInfo(url=webapp_url),
                )
            ]
        ]
    )
    welcome_text = (
        "👋 **Добро пожаловать в «Ангел и Демон»!**\n\n"
        "Стоишь перед сложным выбором и сомневаешься?\n\n"
        "Твою ситуацию разберут две противоположные стороны:\n"
        "🕊 **Ангел** - совесть, разум и спокойствие\n"
        "🔥 **Демон** - циничный эгоизм и горькая правда\n"
        "🔮 **Судья** - беспристрастный психологический вердикт\n\n"
        "Жми кнопку ниже, чтобы открыть приложение:"
    )
    await message.answer(welcome_text, reply_markup=keyboard, parse_mode="Markdown")

def _get_item_prices() -> dict[str, int]:
    return {
        "pack_spheres": settings.PRICE_JUDGE_PACK_3,
        "skin_office": settings.PRICE_SKIN_OFFICE,
        "skin_gopnik": settings.PRICE_SKIN_GOPNIK,
    }


def _parse_payment_payload(payload: str) -> tuple[str, int] | None:
    if not payload or ":" not in payload:
        return None
    parts = payload.split(":")
    if len(parts) != 2:
        return None
    item, user_id_str = parts
    if item not in _get_item_prices():
        return None
    try:
        user_id = int(user_id_str)
    except ValueError:
        return None
    if user_id <= 0:
        return None
    return item, user_id


@bot_router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    parsed = _parse_payment_payload(pre_checkout_query.invoice_payload)
    if not parsed:
        logger.warning(
            "Отклонён pre_checkout_query с некорректным payload: %r",
            pre_checkout_query.invoice_payload,
        )
        await pre_checkout_query.answer(
            ok=False, error_message="Некорректные данные заказа."
        )
        return

    item, user_id = parsed
    if pre_checkout_query.currency != "XTR":
        logger.warning(
            "Отклонён pre_checkout_query с неверной валютой %r (payload=%r)",
            pre_checkout_query.currency,
            pre_checkout_query.invoice_payload,
        )
        await pre_checkout_query.answer(
            ok=False, error_message="Неподдерживаемая валюта оплаты."
        )
        return

    expected_amount = _get_item_prices()[item]
    if pre_checkout_query.total_amount != expected_amount:
        logger.warning(
            "Отклонён pre_checkout_query: сумма %r != ожидаемой %r (payload=%r)",
            pre_checkout_query.total_amount,
            expected_amount,
            pre_checkout_query.invoice_payload,
        )
        await pre_checkout_query.answer(
            ok=False, error_message="Сумма платежа не совпадает с ценой товара."
        )
        return

    if item in ("skin_gopnik", "skin_office"):
        skin_name = item.removeprefix("skin_")
        try:
            async with aiosqlite.connect(settings.DB_PATH) as db:
                user = await get_or_create_user(db, user_id)
                if skin_name in user["unlocked_skins"]:
                    await pre_checkout_query.answer(
                        ok=False,
                        error_message="Этот скин уже разблокирован в вашем профиле.",
                    )
                    return
        except Exception:
            logger.exception(
                "Ошибка проверки скина %s для пользователя %s на pre_checkout_query",
                skin_name,
                user_id,
            )
            await pre_checkout_query.answer(
                ok=False, error_message="Ошибка проверки заказа. Попробуйте позже."
            )
            return

    await pre_checkout_query.answer(ok=True)


@bot_router.message(F.successful_payment)
async def process_successful_payment(message: Message):
    payment = message.successful_payment
    if not payment:
        return

    parsed = _parse_payment_payload(payment.invoice_payload)
    if not parsed:
        logger.error(
            "Получен successful_payment с некорректным payload: %r (from_user=%s)",
            payment.invoice_payload,
            message.from_user.id if message.from_user else None,
        )
        await message.answer(
            "⚠️ Оплата прошла, но возникла ошибка при обработке заказа. Обратитесь в поддержку."
        )
        return

    item, user_id = parsed
    expected_amount = _get_item_prices()[item]
    if payment.currency != "XTR" or payment.total_amount != expected_amount:
        logger.error(
            "Несоответствие параметров successful_payment: payload=%r, currency=%r, total_amount=%r, expected=%r",
            payment.invoice_payload,
            payment.currency,
            payment.total_amount,
            expected_amount,
        )
        await message.answer(
            "⚠️ Оплата прошла, но параметры заказа не совпали. Обратитесь в поддержку."
        )
        return

    try:
        async with aiosqlite.connect(settings.DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            if item == "pack_spheres":
                await add_judge_spheres(db, user_id, 3)
            elif item in ("skin_gopnik", "skin_office"):
                skin_name = item.removeprefix("skin_")
                await unlock_skin(db, user_id, skin_name)
    except Exception:
        logger.exception(
            "Ошибка при начислении товара %s пользователю %s", item, user_id
        )
        await message.answer(
            "⚠️ Оплата прошла, но не удалось начислить товар. Обратитесь в поддержку."
        )
        return

    await message.answer("🎉 Оплата через Telegram Stars прошла успешно! Товары добавлены в твой профиль.")


dp.include_router(bot_router)
