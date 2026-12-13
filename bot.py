import os, asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = "9039265398:AAEkaTkIJ-" + "zAliUJ8jbJ781w0xj0n3qetpo"
ADMIN_ID = 9248149429
CHANNEL_ID = "@insiderefootball"
BUY_BANNER_PHOTO = ""
ADMIN_LIST = "▪️ Ega: @Ilkhomov_707\n▪️ Ega: @akhtamovich11\n▪️ Admin: @ilxomovabu"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ads_storage = {}

class SellForm(StatesGroup):
    photo, price, obmen, security, info, contact = State(), State(), State(), State(), State(), State()

class BuyForm(StatesGroup):
    budget, requirements, contact = State(), State(), State()

def main_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="➕ E'lon berish"), KeyboardButton(text="📁 E'lonlarim")],
        [KeyboardButton(text="👨‍💻 Adminlar"), KeyboardButton(text="💰 Balans")],
        [KeyboardButton(text="💰 E'lon narxlari")]
    ], resize_keyboard=True)

def cancel_menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True)

@dp.message(F.text == "❌ Bekor qilish")
@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    t = "❌ Bekor qilindi." if message.text == "❌ Bekor qilish" else "⚽ <b>eFootball™ Savdo Markazi</b>\n🎁 Hozircha e'lon berish <b>TEKIN</b>!"
    await message.answer(t, reply_markup=main_menu(), parse_mode="HTML")

@dp.message(F.text == "👨‍💻 Adminlar")
async def show_admins(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(f"♻️ <b>GARANT ADMINLAR:</b>\n\n{ADMIN_LIST}", reply_markup=main_menu(), parse_mode="HTML")

@dp.message(F.text == "💰 E'lon narxlari")
async def show_prices(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("📊 <b>Narxlar:</b>\n🔺 Sotish — 3 000 so'm\n🔻 Olish — 3 000 so'm\n\n🎁 <b>Hozircha aksiya: TEKIN (0 so'm)!</b>", reply_markup=main_menu(), parse_mode="HTML")

@dp.message(F.text == "💰 Balans")
async def show_bal(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("💳 Balans: <b>0 so'm</b>\n🎁 Hozircha e'lon joylash bepul!", reply_markup=main_menu(), parse_mode="HTML")

@dp.message(F.text == "📁 E'lonlarim")
async def my_ads(m: types.Message, state: FSMContext):
    await state.clear()
    c = len([a for a in ads_storage.values() if a["uid"] == m.from_user.id])
    await m.answer(f"📁 E'lonlaringiz soni: <b>{c} ta</b>", reply_markup=main_menu(), parse_mode="HTML")

@dp.message(F.text == "➕ E'lon berish")
async def start_ad(m: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔺 Sotish e'loni", callback_data="t_sell"), InlineKeyboardButton(text="🔻 Olish e'loni", callback_data="t_buy")]])
    await m.answer("❓ <b>Qanday turdagi e'lon joylamoqchisiz?</b>", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data == "t_sell")
async def s_start(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(SellForm.photo)
    await c.message.delete()
    await c.message.answer("📸 Akkaunt rasmini yuboring (1 dona):", reply_markup=cancel_menu())

@dp.message(SellForm.photo, F.photo)
async def s_photo(m: types.Message, state: FSMContext):
    await state.update_data(photo=m.photo[-1].file_id)
    await state.set_state(SellForm.price)
    await m.answer("💵 Narxini yozing (Masalan: 115 000 so'm):", reply_markup=cancel_menu())

@dp.message(SellForm.price)
async def s_price(m: types.Message, state: FSMContext):
    await state.update_data(price=m.text)
    await state.set_state(SellForm.obmen)
    await m.answer("♻️ Obmen ko'rish bormi? (Ha / Yo'q):", reply_markup=cancel_menu())

@dp.message(SellForm.obmen)
async def s_obmen(m: types.Message, state: FSMContext):
    await state.update_data(obmen=m.text)
    await state.set_state(SellForm.security)
    await m.answer("⚠️ Google & Game Center holati? (Masalan: Toza):", reply_markup=cancel_menu())

@dp.message(SellForm.security)
async def s_sec(m: types.Message, state: FSMContext):
    await state.update_data(security=m.text)
    await state.set_state(SellForm.info)
    await m.answer("📝 Qo'shimcha ma'lumot yozing:", reply_markup=cancel_menu())

@dp.message(SellForm.info)
async def s_info(m: types.Message, state: FSMContext):
    await state.update_data(info=m.text)
    await state.set_state(SellForm.contact)
    await m.answer("☎️ Telegram username yozing (Masalan: @Ilkhomov_707):", reply_markup=cancel_menu())

@dp.message(SellForm.contact)
async def s_end(m: types.Message, state: FSMContext):
    d = await state.get_data()
    await state.clear()
    aid = str(m.message_id)
    txt = f"<b>#SOTILADI</b>\n\n💵 <b>Narx:</b> {d['price']}\n♻️ <b>Obmen:</b> {d['obmen']}\n⚠️ <b>Google/GC:</b> {d['security']}\n☎️ <b>Murojaat:</b> {m.text}\n\n📋 <b>Ma'lumot:</b>\n{d['info']}\n\n♻️ <b>GARANT ADMINLAR:</b>\n{ADMIN_LIST}\n\n🔻 <b>BOT:</b> @efootball_uz_shop_bot"
    ads_storage[aid] = {"uid": m.from_user.id, "photo": d["photo"], "txt": txt, "is_p": True, "type": "sell", "mid": None}
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ok_{aid}"), InlineKeyboardButton(text="❌ Rad etish", callback_data=f"no_{aid}")]])
    await bot.send_photo(ADMIN_ID, d["photo"], caption=f"🆕 <b>SOTISH E'LONI:</b>\n\n{txt}", reply_markup=kb, parse_mode="HTML")
    await m.answer("✅ E'loningiz adminga yuborildi!", reply_markup=main_menu())

@dp.callback_query(F.data == "t_buy")
async def b_start(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(BuyForm.budget)
    await c.message.delete()
    await c.message.answer("💵 Byudjetingiz qancha? (Masalan: 150 000 so'm):", reply_markup=cancel_menu())

@dp.message(BuyForm.budget)
async def b_bud(m: types.Message, state: FSMContext):
    await state.update_data(budget=m.text)
    await state.set_state(BuyForm.requirements)
    await m.answer("📋 Qanday akkaunt kerak?", reply_markup=cancel_menu())

@dp.message(BuyForm.requirements)
async def b_req(m: types.Message, state: FSMContext):
    await state.update_data(requirements=m.text)
    await state.set_state(BuyForm.contact)
    await m.answer("☎️ Telegram username yozing:", reply_markup=cancel_menu())

@dp.message(BuyForm.contact)
async def b_end(m: types.Message, state: FSMContext):
    d = await state.get_data()
    await state.clear()
    aid = str(m.message_id)
    txt = f"<b>#OLINADI</b>\n\n💵 <b>Byudjet:</b> {d['budget']}\n📋 <b>Talablar:</b>\n{d['requirements']}\n☎️ <b>Murojaat:</b> {m.text}\n\n♻️ <b>GARANT ADMINLAR:</b>\n{ADMIN_LIST}\n\n🔻 <b>BOT:</b> @efootball_uz_shop_bot"
    bn = BUY_BANNER_PHOTO.strip()
    has_p = len(bn) > 5
    ads_storage[aid] = {"uid": m.from_user.id, "photo": bn if has_p else None, "txt": txt, "is_p": has_p, "type": "buy", "mid": None}
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ok_{aid}"), InlineKeyboardButton(text="❌ Rad etish", callback_data=f"no_{aid}")]])
    if has_p:
        await bot.send_photo(ADMIN_ID, bn, caption=f"🆕 <b>OLISH E'LONI:</b>\n\n{txt}", reply_markup=kb, parse_mode="HTML")
    else:
        await bot.send_message(ADMIN_ID, f"🆕 <b>OLISH E'LONI:</b>\n\n{txt}", reply_markup=kb, parse_mode="HTML")
    await m.answer("✅ Olish e'loningiz adminga yuborildi!", reply_markup=main_menu())

@dp.message(F.photo)
async def get_fid(m: types.Message):
    if m.from_user.id == ADMIN_ID:
        await m.answer(f"🖼 <b>Rasm kodi:</b>\n\n<code>{m.photo[-1].file_id}</code>", parse_mode="HTML")

@dp.callback_query(F.data.startswith("ok_"))
async def app_ad(c: types.CallbackQuery):
    aid = c.data.split("_")[1]
    ad = ads_storage.get(aid)
    if not ad:
        return await c.answer("Topilmadi!", show_alert=True)
    if ad["is_p"]:
        m = await bot.send_photo(CHANNEL_ID, ad["photo"], caption=ad["txt"], parse_mode="HTML")
        await c.message.edit_caption(caption="✅ <b>Kanalga joylandi!</b>", parse_mode="HTML")
    else:
        m = await bot.send_message(CHANNEL_ID, ad["txt"], parse_mode="HTML")
        await c.message.edit_text(text="✅ <b>Kanalga joylandi!</b>", parse_mode="HTML")
    ad["mid"] = m.message_id
    b_txt = "🔴 Sotildi (#SOTILDI)" if ad["type"] == "sell" else "🟢 Olindi (#OLINDI)"
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=b_txt, callback_data=f"dn_{aid}")]])
    await bot.send_message(ad["uid"], "🎉 E'loningiz kanalga chiqdi! Ish bitgach bosing:", reply_markup=kb)

@dp.callback_query(F.data.startswith("no_"))
async def rej_ad(c: types.CallbackQuery):
    aid = c.data.split("_")[1]
    ad = ads_storage.get(aid)
    if c.message.photo:
        await c.message.edit_caption(caption="❌ <b>Rad etildi.</b>", parse_mode="HTML")
    else:
        await c.message.edit_text(text="❌ <b>Rad etildi.</b>", parse_mode="HTML")
    if ad:
        await bot.send_message(ad["uid"], "❌ E'loningiz rad etildi.")

@dp.callback_query(F.data.startswith("dn_"))
async def done_ad(c: types.CallbackQuery):
    aid = c.data.split("_")[1]
    ad = ads_storage.get(aid)
    if not ad or not ad["mid"]:
        return await c.answer("Xato!", show_alert=True)
    nt = ad["txt"].replace("#SOTILADI", "#SOTILDI ✅") if ad["type"] == "sell" else ad["txt"].replace("#OLINADI", "#OLINDI ✅")
    if ad["is_p"]:
        await bot.edit_message_caption(chat_id=CHANNEL_ID, message_id=ad["mid"], caption=nt, parse_mode="HTML")
    else:
        await bot.edit_message_text(chat_id=CHANNEL_ID, message_id=ad["mid"], text=nt, parse_mode="HTML")
    await c.message.edit_text("✅ Kanalda yopildi!", parse_mode="HTML")

async def web_h(r):
    return web.Response(text="OK")

async def main():
