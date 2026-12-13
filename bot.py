import os
import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)

# ================= SOZLAMALAR =================
BOT_TOKEN = "9039265398:AAEkaTkIJ-" + "zAliUJ8jbJ781w0xj0n3qetpo"
ADMIN_ID = 9248149429
CHANNEL_ID = "@insiderefootball"
ADMIN_LIST = (
    "▪️ Ega: @Ilkhomov_707\n"
    "▪️ Ega: @akhtamovich11\n"
    "▪️ Admin: @ilxomovabu"
)
# ==============================================

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_balances = {}
ads_storage = {}

class AdForm(StatesGroup):
    ad_type = State()
    photo = State()
    price = State()
    obmen = State()
    security = State()
    info = State()
    contact = State()

def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ E'lon berish"), KeyboardButton(text="📁 E'lonlarim")],
            [KeyboardButton(text="👨‍💻 Adminlar"), KeyboardButton(text="💰 Balans")],
            [KeyboardButton(text="💰 E'lon narxlari")]
        ],
        resize_keyboard=True
    )

@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    uid = message.from_user.id
    if uid not in user_balances:
        user_balances[uid] = 5000
    await message.answer(
        f"Assalomu alaykum, {message.from_user.full_name}!\n"
        f"⚽ <b>eFootball™ | Akkaunt Savdo Markazi</b> botiga xush kelibsiz!\n\n"
        f"Quyidagi menyudan kerakli bo'limni tanlang:",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )

@dp.message(F.text == "👨‍💻 Adminlar")
async def show_admins(message: types.Message):
    await message.answer(
        f"♻️ <b>OLDI-SOTDI GARANT ADMINLAR:</b>\n\n{ADMIN_LIST}",
        parse_mode="HTML"
    )

@dp.message(F.text == "💰 E'lon narxlari")
async def show_prices(message: types.Message):
    await message.answer(
        "📊 <b>E'lon joylash narxlari:</b>\n\n"
        "🔺 Sotish e'loni — <b>5 000 so'm</b>\n"
        "🔻 Olish e'loni — <b>3 000 so'm</b>\n\n"
        "💳 Hisobni to'ldirish uchun adminlarga murojaat qiling.",
        parse_mode="HTML"
    )

@dp.message(F.text == "💰 Balans")
async def show_balance(message: types.Message):
    bal = user_balances.get(message.from_user.id, 0)
    await message.answer(f"💳 Sizning balansingiz: <b>{bal} so'm</b>", parse_mode="HTML")

@dp.message(F.text == "📁 E'lonlarim")
async def my_ads(message: types.Message):
    uid = message.from_user.id
    user_ads = [ad for ad in ads_storage.values() if ad["user_id"] == uid]
    if not user_ads:
        await message.answer("📭 Sizda hali joylangan e'lonlar yo'q.")
        return
    await message.answer(f"📁 Sizning jami e'lonlaringiz soni: <b>{len(user_ads)} ta</b>", parse_mode="HTML")

@dp.message(F.text == "➕ E'lon berish")
async def start_ad(message: types.Message, state: FSMContext):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔺 Sotish e'loni", callback_data="type_sotish"),
            InlineKeyboardButton(text="🔻 Olish e'loni", callback_data="type_olish")
        ]
    ])
    await message.answer(
        "❓ <b>Qanday turdagi e'lon joylamoqchisiz?</b>\n\n"
        "E'lon joylashni boshlash uchun pastdagi tugmalardan foydalaning:",
        reply_markup=kb,
        parse_mode="HTML"
    )

@dp.callback_query(F.data.startswith("type_"))
async def choose_type(call: types.CallbackQuery, state: FSMContext):
    ad_type = "#SOTILADI" if call.data == "type_sotish" else "#OLINADI"
    await state.update_data(ad_type=ad_type)
    await state.set_state(AdForm.photo)
    await call.message.edit_text("📸 Akkaunt rasmini yuboring (1 dona rasm):")

@dp.message(AdForm.photo, F.photo)
async def get_photo(message: types.Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await state.update_data(photo=photo_id)
    await state.set_state(AdForm.price)
    await message.answer("💵 Akkaunt narxini yozing (Masalan: 115 000 so'm):")

@dp.message(AdForm.price)
async def get_price(message: types.Message, state: FSMContext):
    await state.update_data(price=message.text)
    await state.set_state(AdForm.obmen)
    await message.answer("♻️ Obmen ko'rish bormi? (Ha / Yo'q):")

@dp.message(AdForm.obmen)
async def get_obmen(message: types.Message, state: FSMContext):
    await state.update_data(obmen=message.text)
    await state.set_state(AdForm.security)
    await message.answer("⚠️ Google & Game Center holati qanday? (Masalan: Toza):")

@dp.message(AdForm.security)
async def get_security(message: types.Message, state: FSMContext):
    await state.update_data(security=message.text)
    await state.set_state(AdForm.info)
    await message.answer("📝 Qo'shimcha ma'lumot yozing (Masalan: Top toza akk, 5x epic, Limit 5ta):")

@dp.message(AdForm.info)
async def get_info(message: types.Message, state: FSMContext):
    await state.update_data(info=message.text)
    await state.set_state(AdForm.contact)
    await message.answer("☎️ Murojaat uchun Telegram username yozing (Masalan: @Ilkhomov_707):")

@dp.message(AdForm.contact)
async def get_contact(message: types.Message, state: FSMContext):
    await state.update_data(contact=message.text)
    data = await state.get_data()
    await state.clear()

    ad_id = str(message.message_id)
    caption = (
        f"<b>{data['ad_type']}</b>\n\n"
        f"💵 <b>Narx:</b> {data['price']}\n"
        f"♻️ <b>Obmen ko'rish:</b> {data['obmen']}\n"
        f"⚠️ <b>Google & Game Center:</b> {data['security']}\n"
        f"☎️ <b>Murojaat:</b> {data['contact']}\n\n"
        f"📋 <b>Qo'shilgan ma'lumot:</b>\n{data['info']}\n\n"
        f"♻️ <b>OLDI-SOTDI GARANT ADMINLAR:</b>\n{ADMIN_LIST}\n\n"
        f"🔻 <b>ELON BERISH UCHUN BOTIMIZ:</b>\n@efootball_uz_shop_bot"
    )

    ads_storage[ad_id] = {
        "user_id": message.from_user.id,
        "photo": data["photo"],
        "caption": caption,
        "channel_msg_id": None
    }

    admin_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve_{ad_id}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject_{ad_id}")
        ]
    ])
    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=data["photo"],
        caption=f"🆕 <b>Yangi e'lon tekshiruvga keldi:</b>\n\n{caption}",
        reply_markup=admin_kb,
        parse_mode="HTML"
    )
    await message.answer("✅ E'loningiz adminga yuborildi! Tekshiruvdan o'tgach kanalga chiqadi.")

@dp.callback_query(F.data.startswith("approve_"))
async def approve_ad(call: types.CallbackQuery):
    ad_id = call.data.split("_")[1]
    ad = ads_storage.get(ad_id)
    if not ad:
        await call.answer("E'lon topilmadi!", show_alert=True)
        return

    sent_msg = await bot.send_photo(
        chat_id=CHANNEL_ID,
        photo=ad["photo"],
        caption=ad["caption"],
        parse_mode="HTML"
    )
    ad["channel_msg_id"] = sent_msg.message_id

    await call.message.edit_caption(caption="✅ <b>E'lon kanalga joylandi!</b>", parse_mode="HTML")

    sold_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔴 Akkaunt sotildi (#SOTILDI)", callback_data=f"sold_{ad_id}")]
    ])
    await bot.send_message(
        chat_id=ad["user_id"],
        text="🎉 E'loningiz @insiderefootball kanaliga chiqarildi! Akkaunt sotilgach quyidagi tugmani bosing:",
        reply_markup=sold_kb
    )

@dp.callback_query(F.data.startswith("reject_"))
async def reject_ad(call: types.CallbackQuery):
    ad_id = call.data.split("_")[1]
    ad = ads_storage.get(ad_id)
    await call.message.edit_caption(caption="❌ <b>E'lon rad etildi.</b>", parse_mode="HTML")
    if ad:
        await bot.send_message(ad["user_id"], "❌ Uzr, e'loningiz admin tomonidan rad etildi.")

@dp.callback_query(F.data.startswith("sold_"))
async def mark_sold(call: types.CallbackQuery):
    ad_id = call.data.split("_")[1]
    ad = ads_storage.get(ad_id)
    if not ad or not ad["channel_msg_id"]:
        await call.answer("Xatolik yuz berdi!", show_alert=True)
        return

    new_caption = ad["caption"].replace("#SOTILADI", "#SOTILDI ✅")
    await bot.edit_message_caption(
        chat_id=CHANNEL_ID,
        message_id=ad["channel_msg_id"],
        caption=new_caption,
        parse_mode="HTML"
    )
    await call.message.edit_text("✅ E'loningiz kanalda <b>#SOTILDI</b> holatiga o'zgartirildi!", parse_mode="HTML")

async def handle_web(request):
    return web.Response(text="Bot ishlayapti!")

async def main():
    app = web.Application()
    app.router.add_get("/", handle_web)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
