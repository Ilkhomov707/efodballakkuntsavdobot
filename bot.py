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
BUY_BANNER_PHOTO = "AgACAgIAAxkBAAOyax6VsxKIZpzm6CB4qbXu8UrsuhUAAj4maxvbrPlIsX19mSPY-dkBAAMCAAN5AAM9BA"
ADMIN_LIST = "▪️ Ega: @Ilkhomov_707\n▪️ Ega: @akhtamovich11\n▪️ Admin: @ilxomovabu"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ads = {}

class Sell(StatesGroup):
    p, pr, ob, sc, inf, ct = State(), State(), State(), State(), State(), State()

class Buy(StatesGroup):
    bg, rq, ct = State(), State(), State()

def menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="➕ E'lon berish"), KeyboardButton(text="📁 E'lonlarim")], [KeyboardButton(text="👨‍💻 Adminlar"), KeyboardButton(text="💰 Balans")], [KeyboardButton(text="💰 E'lon narxlari")]], resize_keyboard=True)

def c_menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True)

@dp.message(F.text == "❌ Bekor qilish")
@dp.message(CommandStart())
async def st(m: types.Message, state: FSMContext):
    await state.clear()
    t = "❌ Bekor qilindi." if m.text == "❌ Bekor qilish" else "⚽ <b>eFootball™ Savdo Markazi</b>\n🎁 Hozircha e'lon berish <b>BEPUL</b>!"
    await m.answer(t, reply_markup=menu(), parse_mode="HTML")

@dp.message(F.text == "👨‍💻 Adminlar")
async def adm(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(f"♻️ <b>GARANT ADMINLAR:</b>\n\n{ADMIN_LIST}", reply_markup=menu(), parse_mode="HTML")

@dp.message(F.text == "💰 E'lon narxlari")
async def prc(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("📊 <b>Narxlar:</b>\n🔺 Sotish — 3 000 so'm\n🔻 Olish — 3 000 so'm\n\n🎁 <b>Hozircha TEKIN (0 so'm)!</b>", reply_markup=menu(), parse_mode="HTML")

@dp.message(F.text == "💰 Balans")
async def bal(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("💳 Balans: <b>0 so'm</b>\n🎁 Hozircha e'lon berish bepul!", reply_markup=menu(), parse_mode="HTML")

@dp.message(F.text == "📁 E'lonlarim")
async def mya(m: types.Message, state: FSMContext):
    await state.clear()
    c = len([a for a in ads.values() if a["u"] == m.from_user.id])
    await m.answer(f"📁 E'lonlaringiz: <b>{c} ta</b>", reply_markup=menu(), parse_mode="HTML")

@dp.message(F.text == "➕ E'lon berish")
async def add(m: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔺 Sotish e'loni", callback_data="ts"), InlineKeyboardButton(text="🔻 Olish e'loni", callback_data="tb")]])
    await m.answer("❓ <b>Qanday e'lon joylamoqchisiz?</b>", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data == "ts")
async def s1(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Sell.p)
    await c.message.delete()
    await c.message.answer("📸 Akkaunt rasmini yuboring:", reply_markup=c_menu())

@dp.message(Sell.p, F.photo)
async def s2(m: types.Message, state: FSMContext):
    await state.update_data(p=m.photo[-1].file_id)
    await state.set_state(Sell.pr)
    await m.answer("💵 Narxini yozing:", reply_markup=c_menu())

@dp.message(Sell.pr)
async def s3(m: types.Message, state: FSMContext):
    await state.update_data(pr=m.text)
    await state.set_state(Sell.ob)
    await m.answer("♻️ Obmen bormi? (Ha / Yo'q):", reply_markup=c_menu())

@dp.message(Sell.ob)
async def s4(m: types.Message, state: FSMContext):
    await state.update_data(ob=m.text)
    await state.set_state(Sell.sc)
    await m.answer("⚠️ Google & Game Center holati:", reply_markup=c_menu())

@dp.message(Sell.sc)
async def s5(m: types.Message, state: FSMContext):
    await state.update_data(sc=m.text)
    await state.set_state(Sell.inf)
    await m.answer("📝 Qo'shimcha ma'lumot yozing:", reply_markup=c_menu())

@dp.message(Sell.inf)
async def s6(m: types.Message, state: FSMContext):
    await state.update_data(inf=m.text)
    await state.set_state(Sell.ct)
    await m.answer("☎️ Telegram username yozing:", reply_markup=c_menu())

@dp.message(Sell.ct)
async def s7(m: types.Message, state: FSMContext):
    d = await state.get_data()
    await state.clear()
    i = str(m.message_id)
    t = f"<b>#SOTILADI</b>\n\n💵 <b>Narx:</b> {d['pr']}\n♻️ <b>Obmen:</b> {d['ob']}\n⚠️ <b>Google/GC:</b> {d['sc']}\n☎️ <b>Murojaat:</b> {m.text}\n\n📋 <b>Ma'lumot:</b>\n{d['inf']}\n\n♻️ <b>GARANT ADMINLAR:</b>\n{ADMIN_LIST}\n\n🔻 <b>BOT:</b> @efootball_uz_shop_bot"
    ads[i] = {"u": m.from_user.id, "p": d["p"], "t": t, "ip": True, "tp": "s", "m": None}
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ok_{i}"), InlineKeyboardButton(text="❌ Rad etish", callback_data=f"no_{i}")]])
    await bot.send_photo(ADMIN_ID, d["p"], caption=f"🆕 <b>SOTISH E'LONI:</b>\n\n{t}", reply_markup=kb, parse_mode="HTML")
    await m.answer("✅ E'lon adminga yuborildi!", reply_markup=menu())

@dp.callback_query(F.data == "tb")
async def b1(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Buy.bg)
    await c.message.delete()
    await c.message.answer("💵 Byudjetingiz qancha?", reply_markup=c_menu())

@dp.message(Buy.bg)
async def b2(m: types.Message, state: FSMContext):
    await state.update_data(bg=m.text)
    await state.set_state(Buy.rq)
    await m.answer("📋 Qanday akkaunt kerak?", reply_markup=c_menu())

@dp.message(Buy.rq)
async def b3(m: types.Message, state: FSMContext):
    await state.update_data(rq=m.text)
    await state.set_state(Buy.ct)
    await m.answer("☎️ Telegram username yozing:", reply_markup=c_menu())

@dp.message(Buy.ct)
async def b4(m: types.Message, state: FSMContext):
    d = await state.get_data()
    await state.clear()
    i = str(m.message_id)
    t = f"<b>#OLINADI</b>\n\n💵 <b>Byudjet:</b> {d['bg']}\n📋 <b>Talablar:</b>\n{d['rq']}\n☎️ <b>Murojaat:</b> {m.text}\n\n♻️ <b>GARANT ADMINLAR:</b>\n{ADMIN_LIST}\n\n🔻 <b>BOT:</b> @efootball_uz_shop_bot"
    bn = BUY_BANNER_PHOTO.strip()
    hp = len(bn) > 5
    ads[i] = {"u": m.from_user.id, "p": bn if hp else None, "t": t, "ip": hp, "tp": "b", "m": None}
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ok_{i}"), InlineKeyboardButton(text="❌ Rad etish", callback_data=f"no_{i}")]])
    if hp: await bot.send_photo(ADMIN_ID, bn, caption=f"🆕 <b>OLISH E'LONI:</b>\n\n{t}", reply_markup=kb, parse_mode="HTML")
    else: await bot.send_message(ADMIN_ID, f"🆕 <b>OLISH E'LONI:</b>\n\n{t}", reply_markup=kb, parse_mode="HTML")
    await m.answer("✅ Olish e'loningiz adminga yuborildi!", reply_markup=menu())

@dp.message(F.photo)
async def fid(m: types.Message):
    if m.from_user.id == ADMIN_ID: await m.answer(f"🖼 <b>Rasm kodi:</b>\n\n<code>{m.photo[-1].file_id}</code>", parse_mode="HTML")

@dp.callback_query(F.data.startswith("ok_"))
async def ok(c: types.CallbackQuery):
    i = c.data.split("_")[1]
    a = ads.get(i)
    if not a: return await c.answer("Topilmadi!", show_alert=True)
    if a["ip"]:
        m = await bot.send_photo(CHANNEL_ID, a["p"], caption=a["t"], parse_mode="HTML")
        await c.message.edit_caption(caption="✅ <b>Kanalga joylandi!</b>", parse_mode="HTML")
    else:
        m = await bot.send_message(CHANNEL_ID, a["t"], parse_mode="HTML")
        await c.message.edit_text(text="✅ <b>Kanalga joylandi!</b>", parse_mode="HTML")
    a["m"] = m.message_id
    bt = "🔴 Sotildi (#SOTILDI)" if a["tp"] == "s" else "🟢 Olindi (#OLINDI)"
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=bt, callback_data=f"dn_{i}")]])
    await bot.send_message(a["u"], "🎉 E'loningiz kanalga chiqdi! Ish bitgach bosing:", reply_markup=kb)

@dp.callback_query(F.data.startswith("no_"))
async def no(c: types.CallbackQuery):
    a = ads.get(c.data.split("_")[1])
    if c.message.photo: await c.message.edit_caption(caption="❌ <b>Rad etildi.</b>", parse_mode="HTML")
    else: await c.message.edit_text(text="❌ <b>Rad etildi.</b>", parse_mode="HTML")
    if a: await bot.send_message(a["u"], "❌ E'loningiz rad etildi.")

@dp.callback_query(F.data.startswith("dn_"))
async def dn(c: types.CallbackQuery):
    a = ads.get(c.data.split("_")[1])
    if not a or not a["m"]: return await c.answer("Xato!", show_alert=True)
    nt = a["t"].replace("#SOTILADI", "#SOTILDI ✅") if a["tp"] == "s" else a["t"].replace("#OLINADI", "#OLINDI ✅")
    if a["ip"]: await bot.edit_message_caption(chat_id=CHANNEL_ID, message_id=a["m"], caption=nt, parse_mode="HTML")
    else: await bot.edit_message_text(chat_id=CHANNEL_ID, message_id=a["m"], text=nt, parse_mode="HTML")
    await c.message.edit_text("✅ Kanalda yopildi!", parse_mode="HTML")

async def wh(r): return web.Response(text="OK")
async def main():
    app = web.Application()
    app.router.add_get("/", wh)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 8080))).start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__": asyncio.run(main())
