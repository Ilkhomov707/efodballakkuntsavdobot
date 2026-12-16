import os, asyncio
from datetime import datetime, timedelta, timezone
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
ADMIN_LIST = "@Ilkhomov_707\n@akhtamovich11\n@ilxomovabu"

DAILY_LIMIT = 4
DELAY_SECONDS = 0

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ads = {}
user_limits = {}

UZ_TZ = timezone(timedelta(hours=5))

def today_str():
    return datetime.now(UZ_TZ).strftime("%Y-%m-%d")

def check_limit(uid):
    if uid == ADMIN_ID:
        return True, 999
    td = today_str()
    rec = user_limits.get(uid)
    if not rec or rec["date"] != td:
        user_limits[uid] = {"date": td, "count": 0}
        return True, DAILY_LIMIT
    rem = DAILY_LIMIT - rec["count"]
    return rem > 0, rem

def add_limit(uid):
    if uid == ADMIN_ID:
        return
    td = today_str()
    rec = user_limits.get(uid)
    if not rec or rec["date"] != td:
        user_limits[uid] = {"date": td, "count": 1}
    else:
        rec["count"] += 1

def has_spam(text):
    if not text:
        return False
    low = text.lower()
    bad = ["http://", "https://", "t.me/", "telegram.me/", "www.", "@"]
    return any(b in low for b in bad)

class Sell(StatesGroup):
    p, pr, ob, sc, inf = State(), State(), State(), State(), State()

class Buy(StatesGroup):
    bg, rq = State(), State()

class Drop(StatesGroup):
    pr = State()

class PostChan(StatesGroup):
    msg = State()

def menu(uid=0):
    kb = [
        [KeyboardButton(text="➕ E'lon berish"), KeyboardButton(text="📁 E'lonlarim")],
        [KeyboardButton(text="👨‍💻 Adminlar"), KeyboardButton(text="💰 Balans")],
        [KeyboardButton(text="💰 E'lon narxlari")]
    ]
    if uid == ADMIN_ID:
        kb.append([KeyboardButton(text="📢 Kanalga post yuborish"), KeyboardButton(text="⚙️ Avto-rejim")])
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def c_menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True)

def pr_menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="🔄 Faqat obmen")], [KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True)

def ob_menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="✅ Bor"), KeyboardButton(text="❌ Yo'q")], [KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True)

def gc_menu():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="🟢 Toza"), KeyboardButton(text="🔗 Ulangan")], [KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True)

def cap_text(a):
    if a["tp"] == "s":
        if a["sold"]:
            return f"<b>#SOTILDI ✅</b>\n\n<s>💵 <b>Narx:</b> {a['pr']}</s>\n<s>♻️ <b>Obmen:</b> {a['ob']}</s>\n<s>⚠️ <b>Google & Game Center:</b> {a['sc']}</s>\n☎️ <b>Murojaat:</b> Sotildi\n\n📋 <b>Qo'shimcha ma'lumot:</b>\n<blockquote>{a['inf']}</blockquote>\n\n<blockquote>Savdoni garant adminlar bilan qiling !</blockquote>\n\n<blockquote>Oldi sotdi Garant Adminlar:\n{ADMIN_LIST}</blockquote>\n\n<blockquote>E'lon berish uchun @efootball_uz_shop_bot</blockquote>"
        st = "<b>#FAQAT_OBMEN</b>" if a["pr"] == "Faqat obmen" else "<b>#SOTILADI</b>"
        return f"{st}\n\n💵 <b>Narx:</b> {a['pr']}\n♻️ <b>Obmen:</b> {a['ob']}\n⚠️ <b>Google & Game Center:</b> {a['sc']}\n☎️ <b>Murojaat:</b> {a['ct']}\n\n📋 <b>Qo'shimcha ma'lumot:</b>\n<blockquote>{a['inf']}</blockquote>\n\n<blockquote>Savdoni garant adminlar bilan qiling !</blockquote>\n\n<blockquote>Oldi sotdi Garant Adminlar:\n{ADMIN_LIST}</blockquote>\n\n<blockquote>E'lon berish uchun @efootball_uz_shop_bot</blockquote>"
    if a["sold"]:
        return f"<b>#OLINDI ✅</b>\n\n<s>💵 <b>Byudjet:</b> {a['bg']}</s>\n☎️ <b>Murojaat:</b> Olindi\n\n📋 <b>Talablar:</b>\n<blockquote>{a['rq']}</blockquote>\n\n<blockquote>Oldi sotdi Garant Adminlar:\n{ADMIN_LIST}</blockquote>"
    return f"<b>#OLINADI</b>\n\n💵 <b>Byudjet:</b> {a['bg']}\n☎️ <b>Murojaat:</b> {a['ct']}\n\n📋 <b>Talablar:</b>\n<blockquote>{a['rq']}</blockquote>\n\n<blockquote>Savdoni garant adminlar bilan qiling !</blockquote>\n\n<blockquote>Oldi sotdi Garant Adminlar:\n{ADMIN_LIST}</blockquote>\n\n<blockquote>E'lon berish uchun @efootball_uz_shop_bot</blockquote>"

def ad_kb(i, a):
    if a["sold"]:
        return None
    btns = []
    if a["tp"] == "s" and a["pr"] != "Faqat obmen" and a["dr"] > 0:
        btns.append(InlineKeyboardButton(text=f"📉 Narxni tushirish ({a['dr']})", callback_data=f"dr_{i}"))
    bt = "🔴 Sotildi deb belgilash" if a["tp"] == "s" else "🟢 Olindi deb belgilash"
    btns.append(InlineKeyboardButton(text=bt, callback_data=f"dn_{i}"))
    return InlineKeyboardMarkup(inline_keyboard=[btns])

async def publish_ad(i, delay):
    if delay > 0:
        await asyncio.sleep(delay)
    a = ads.get(i)
    if not a or a["m"]:
        return
    cap = cap_text(a)
    try:
        if a["ip"]:
            m = await bot.send_photo(CHANNEL_ID, a["p"], caption=cap, parse_mode="HTML")
        else:
            m = await bot.send_message(CHANNEL_ID, cap, parse_mode="HTML")
        a["m"] = m.message_id
        kb = ad_kb(i, a)
        if a["ip"]:
            await bot.send_photo(a["u"], a["p"], caption=f"🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n{cap}", reply_markup=kb, parse_mode="HTML")
        else:
            await bot.send_message(a["u"], f"🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n{cap}", reply_markup=kb, parse_mode="HTML")
    except Exception as e:
        print("Kanalga joylashda xato:", e)

@dp.message(F.text == "❌ Bekor qilish")
@dp.message(CommandStart())
async def st(m: types.Message, state: FSMContext):
    await state.clear()
    t = "❌ Bekor qilindi." if m.text == "❌ Bekor qilish" else "⚽ <b>eFootball™ Savdo Markazi</b>\n🎁 Hozircha e'lon berish <b>BEPUL</b>!"
    await m.answer(t, reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "⚙️ Avto-rejim")
async def mode_menu(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return
    await state.clear()
    cur = "⚡ Darhol (0 soniya)" if DELAY_SECONDS == 0 else "⏳ 2 daqiqa kutish (120 soniya)"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⚡ Darhol joylash (0 soniya)", callback_data="md_0")],
        [InlineKeyboardButton(text="⏳ 2 daqiqa kutish (120 soniya)", callback_data="md_120")]
    ])
    await m.answer(f"⚙️ <b>Avto-joylash sozlamasi</b>\n\n📌 Hozirgi holat: <b>{cur}</b>\n📊 Kunlik limit: <b>{DAILY_LIMIT} ta e'lon</b>", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data.startswith("md_"))
async def set_mode(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID:
        return
    global DELAY_SECONDS
    DELAY_SECONDS = int(c.data.split("_")[1])
    cur = "⚡ Darhol (0 soniya)" if DELAY_SECONDS == 0 else "⏳ 2 daqiqa kutish (120 soniya)"
    await c.message.edit_text(f"✅ <b>Rejim o'zgartirildi!</b>\n\n📌 Yangi holat: <b>{cur}</b>", parse_mode="HTML")
    await c.answer("Saqlandi!")

@dp.message(F.text == "📢 Kanalga post yuborish")
async def pc1(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return
    await state.set_state(PostChan.msg)
    await m.answer("📢 <b>Kanalga yubormoqchi bo'lgan xabaringizni tashlang</b> (matn, rasm, golos yoki yumaloq video):", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(PostChan.msg)
async def pc2(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID:
        return
    await m.copy_to(chat_id=CHANNEL_ID)
    await state.clear()
    await m.answer("✅ <b>Xabar kanalga yuborildi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "👨‍💻 Adminlar")
async def adm(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(f"♻️ <b>GARANT ADMINLAR:</b>\n\n<blockquote>{ADMIN_LIST}</blockquote>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "💰 E'lon narxlari")
async def prc(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(f"📊 <b>Narxlar:</b>\n🔺 Sotish — 3 000 so'm\n🔻 Olish — 3 000 so'm\n\n🎁 <b>Hozircha TEKIN (0 so'm)!</b>\n📌 Kunlik limit: <b>{DAILY_LIMIT} ta e'lon</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "💰 Balans")
async def bal(m: types.Message, state: FSMContext):
    await state.clear()
    ok, rem = check_limit(m.from_user.id)
    lim_txt = "Cheksiz (Admin)" if m.from_user.id == ADMIN_ID else f"{rem} / {DAILY_LIMIT} ta qoldi"
    await m.answer(f"💳 Balans: <b>0 so'm</b>\n🎁 Hozircha e'lon berish bepul!\n📊 Bugungi limit: <b>{lim_txt}</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "📁 E'lonlarim")
async def mya(m: types.Message, state: FSMContext):
    await state.clear()
    ua = [(i, a) for i, a in ads.items() if a["u"] == m.from_user.id]
    if not ua:
        return await m.answer("📁 Sizda hozircha e'lonlar yo'q.", reply_markup=menu(m.from_user.id))
    await m.answer(f"📁 E'lonlaringiz: <b>{len(ua)} ta</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
    for i, a in ua:
        cap = cap_text(a)
        kb = ad_kb(i, a) if a["m"] else None
        st_t = "" if a["m"] else "\n\n⏳ <i>Navbatda, tez orada kanalga chiqadi...</i>"
        if a["ip"]:
            await m.answer_photo(a["p"], caption=cap + st_t, reply_markup=kb, parse_mode="HTML")
        else:
            await m.answer(cap + st_t, reply_markup=kb, parse_mode="HTML")

@dp.message(F.text == "➕ E'lon berish")
