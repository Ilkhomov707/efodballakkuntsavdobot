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
ADMIN_LIST = "@Ilkhomov_707\n@akhtamovich11\n@ilxomovabu"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ads = {}

class Sell(StatesGroup):
    p, pr, ob, sc, inf = State(), State(), State(), State(), State()

class Buy(StatesGroup):
    bg, rq = State(), State()

class Drop(StatesGroup):
    pr = State()

class PostChan(StatesGroup):
    msg = State()

def menu(uid=0):
    kb = [[KeyboardButton(text="➕ E'lon berish"), KeyboardButton(text="📁 E'lonlarim")], [KeyboardButton(text="👨‍💻 Adminlar"), KeyboardButton(text="💰 Balans")], [KeyboardButton(text="💰 E'lon narxlari")]]
    if uid == ADMIN_ID:
        kb.append([KeyboardButton(text="📢 Kanalga post yuborish")])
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

@dp.message(F.text == "❌ Bekor qilish")
@dp.message(CommandStart())
async def st(m: types.Message, state: FSMContext):
    await state.clear()
    t = "❌ Bekor qilindi." if m.text == "❌ Bekor qilish" else "⚽ <b>eFootball™ Savdo Markazi</b>\n🎁 Hozircha e'lon berish <b>BEPUL</b>!"
    await m.answer(t, reply_markup=menu(m.from_user.id), parse_mode="HTML")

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
    await m.answer("📊 <b>Narxlar:</b>\n🔺 Sotish — 3 000 so'm\n🔻 Olish — 3 000 so'm\n\n🎁 <b>Hozircha TEKIN (0 so'm)!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.message(F.text == "💰 Balans")
async def bal(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("💳 Balans: <b>0 so'm</b>\n🎁 Hozircha e'lon berish bepul!", reply_markup=menu(m.from_user.id), parse_mode="HTML")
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
        st_t = "" if a["m"] else "\n\n⏳ <i>Admin tasdiqlashini kutmoqda...</i>"
        if a["ip"]:
            await m.answer_photo(a["p"], caption=cap + st_t, reply_markup=kb, parse_mode="HTML")
        else:
            await m.answer(cap + st_t, reply_markup=kb, parse_mode="HTML")

@dp.message(F.text == "➕ E'lon berish")
async def add(m: types.Message, state: FSMContext):
    await state.clear()
    if not m.from_user.username:
        return await m.answer("⚠️ <b>E'lon berish uchun Telegram username o'rnating!</b>\n\nSettings ➡️ Username bo'limidan nom qo'yib qayta bosing.", parse_mode="HTML")
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔺 Sotish e'loni", callback_data="ts"), InlineKeyboardButton(text="🔻 Olish e'loni", callback_data="tb")]])
    await m.answer("❓ <b>Qanday e'lon joylamoqchisiz?</b>", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data == "ts")
async def s1(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Sell.p)
    await c.message.delete()
    await c.message.answer("📸 <b>1. Akkaunt rasmini yuboring:</b>", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Sell.p, F.photo)
async def s2(m: types.Message, state: FSMContext):
    await state.update_data(p=m.photo[-1].file_id)
    await state.set_state(Sell.pr)
    await m.answer("💵 <b>2. Narxini raqamlarda yozing</b> (masalan: 150000) yoki tugmani bosing:", reply_markup=pr_menu(), parse_mode="HTML")

@dp.message(Sell.pr)
async def s3(m: types.Message, state: FSMContext):
    if m.text == "🔄 Faqat obmen":
        await state.update_data(pr="Faqat obmen", ob="Bor", rp=0)
        await state.set_state(Sell.sc)
        return await m.answer("⚠️ <b>3. Google & Game Center holati:</b>", reply_markup=gc_menu(), parse_mode="HTML")
    num = m.text.replace(" ", "").replace(".", "").replace(",", "")
    if not num.isdigit():
        return await m.answer("❌ Faqat raqam yozing (masalan: 150000) yoki <b>'🔄 Faqat obmen'</b> bosing:", parse_mode="HTML")
    await state.update_data(pr=f"{int(num):,}".replace(",", " ") + " so'm", rp=int(num))
    await state.set_state(Sell.ob)
    await m.answer("♻️ <b>3. Obmen bormi?</b>", reply_markup=ob_menu(), parse_mode="HTML")

@dp.message(Sell.ob)
async def s4(m: types.Message, state: FSMContext):
    await state.update_data(ob=m.text.replace("✅ ", "").replace("❌ ", ""))
    await state.set_state(Sell.sc)
    await m.answer("⚠️ <b>4. Google & Game Center holati:</b>", reply_markup=gc_menu(), parse_mode="HTML")

@dp.message(Sell.sc)
async def s5(m: types.Message, state: FSMContext):
    await state.update_data(sc=m.text.replace("🟢 ", "").replace("🔗 ", ""))
    await state.set_state(Sell.inf)
    await m.answer("📝 <b>5. Qo'shimcha ma'lumot yozing:</b>", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Sell.inf)
async def s6(m: types.Message, state: FSMContext):
    d = await state.get_data()
    await state.clear()
    i = str(m.message_id)
    ads[i] = {"u": m.from_user.id, "p": d["p"], "pr": d["pr"], "rp": d.get("rp", 0), "ob": d["ob"], "sc": d["sc"], "inf": m.text, "ct": f"@{m.from_user.username}", "ip": True, "tp": "s", "m": None, "dr": 2, "sold": False}
    t = cap_text(ads[i])
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ok_{i}"), InlineKeyboardButton(text="❌ Rad etish", callback_data=f"no_{i}")]])
    await bot.send_photo(ADMIN_ID, d["p"], caption=f"🆕 <b>SOTISH E'LONI:</b>\n\n{t}", reply_markup=kb, parse_mode="HTML")
    await m.answer("✅ <b>E'lon adminga yuborildi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")

@dp.callback_query(F.data == "tb")
async def b1(c: types.CallbackQuery, state: FSMContext):
    await state.set_state(Buy.bg)
    await c.message.delete()
    await c.message.answer("💵 <b>1. Byudjetingiz qancha?</b>", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Buy.bg)
async def b2(m: types.Message, state: FSMContext):
    await state.update_data(bg=m.text)
    await state.set_state(Buy.rq)
    await m.answer("📋 <b>2. Qanday akkaunt kerak?</b>", reply_markup=c_menu(), parse_mode="HTML")

@dp.message(Buy.rq)
async def b3(m: types.Message, state: FSMContext):
    d = await state.get_data()
    await state.clear()
    i = str(m.message_id)
    bn = BUY_BANNER_PHOTO.strip()
    hp = len(bn) > 5
    ads[i] = {"u": m.from_user.id, "p": bn if hp else None, "bg": d["bg"], "rq": m.text, "ct": f"@{m.from_user.username}", "ip": hp, "tp": "b", "m": None, "dr": 0, "sold": False}
    t = cap_text(ads[i])
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"ok_{i}"), InlineKeyboardButton(text="❌ Rad etish", callback_data=f"no_{i}")]])
    if hp:
        await bot.send_photo(ADMIN_ID, bn, caption=f"🆕 <b>OLISH E'LONI:</b>\n\n{t}", reply_markup=kb, parse_mode="HTML")
    else:
        await bot.send_message(ADMIN_ID, f"🆕 <b>OLISH E'LONI:</b>\n\n{t}", reply_markup=kb, parse_mode="HTML")
    await m.answer("✅ <b>Olish e'loningiz adminga yuborildi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
@dp.message(F.photo)
async def fid(m: types.Message):
    if m.from_user.id == ADMIN_ID:
        await m.answer(f"🖼 <b>Rasm kodi:</b>\n\n<code>{m.photo[-1].file_id}</code>", parse_mode="HTML")

@dp.callback_query(F.data.startswith("ok_"))
async def ok(c: types.CallbackQuery):
    i = c.data.split("_")[1]
    a = ads.get(i)
    if not a:
        return await c.answer("Topilmadi!", show_alert=True)
    cap = cap_text(a)
    if a["ip"]:
        m = await bot.send_photo(CHANNEL_ID, a["p"], caption=cap, parse_mode="HTML")
        await c.message.edit_caption(caption="✅ <b>Kanalga joylandi!</b>", parse_mode="HTML")
    else:
        m = await bot.send_message(CHANNEL_ID, cap, parse_mode="HTML")
        await c.message.edit_text(text="✅ <b>Kanalga joylandi!</b>", parse_mode="HTML")
    a["m"] = m.message_id
    kb = ad_kb(i, a)
    if a["ip"]:
        await bot.send_photo(a["u"], a["p"], caption=f"🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n{cap}", reply_markup=kb, parse_mode="HTML")
    else:
        await bot.send_message(a["u"], f"🎉 <b>E'loningiz kanalga chiqdi!</b>\n\n{cap}", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data.startswith("no_"))
async def no(c: types.CallbackQuery):
    i = c.data.split("_")[1]
    a = ads.get(i)
    if c.message.photo:
        await c.message.edit_caption(caption="❌ <b>Rad etildi.</b>", parse_mode="HTML")
    else:
        await c.message.edit_text(text="❌ <b>Rad etildi.</b>", parse_mode="HTML")
    if a:
        await bot.send_message(a["u"], "❌ E'loningiz rad etildi.")
        del ads[i]

@dp.callback_query(F.data.startswith("dr_"))
async def dr1(c: types.CallbackQuery, state: FSMContext):
    i = c.data.split("_")[1]
    a = ads.get(i)
    if not a or not a["m"] or a["sold"] or a["dr"] <= 0:
        return await c.answer("Mumkin emas!", show_alert=True)
    await state.set_state(Drop.pr)
    await state.update_data(aid=i)
    await c.message.answer(f"📉 <b>Yangi pastroq narxni kiriting</b> (masalan: 120000).\n📌 Qolgan imkoniyat: <b>{a['dr']} marta</b>.", reply_markup=c_menu(), parse_mode="HTML")
    await c.answer()

@dp.message(Drop.pr)
async def dr2(m: types.Message, state: FSMContext):
    d = await state.get_data()
    i = d["aid"]
    a = ads.get(i)
    if not a:
        await state.clear()
        return await m.answer("❌ E'lon topilmadi.", reply_markup=menu(m.from_user.id))
    num = m.text.replace(" ", "").replace(".", "").replace(",", "")
    if not num.isdigit():
        return await m.answer("❌ Faqat raqam yozing (masalan: 120000):")
    nv = int(num)
    if a["rp"] > 0 and nv >= a["rp"]:
        return await m.answer(f"❌ Yangi narx hozirgisidan ({a['rp']:,} so'm) <b>pastroq</b> bo'lishi kerak!".replace(",", " "), parse_mode="HTML")
    old = f"{a['rp']:,}".replace(",", " ") if a["rp"] > 0 else a["pr"]
    new = f"{nv:,}".replace(",", " ") + " so'm"
    a["pr"] = f"<s>{old}</s> ➡️ <b>{new}</b>"
    a["rp"] = nv
    a["dr"] -= 1
    await state.clear()
    cap = cap_text(a)
    if a["ip"]:
        await bot.edit_message_caption(chat_id=CHANNEL_ID, message_id=a["m"], caption=cap, parse_mode="HTML")
        await m.answer("✅ <b>Narx tushirildi va kanalda yangilandi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
        await m.answer_photo(a["p"], caption=cap, reply_markup=ad_kb(i, a), parse_mode="HTML")
    else:
        await bot.edit_message_text(chat_id=CHANNEL_ID, message_id=a["m"], text=cap, parse_mode="HTML")
        await m.answer("✅ <b>Narx tushirildi va kanalda yangilandi!</b>", reply_markup=menu(m.from_user.id), parse_mode="HTML")
        await m.answer(cap, reply_markup=ad_kb(i, a), parse_mode="HTML")

@dp.callback_query(F.data.startswith("dn_"))
async def dn(c: types.CallbackQuery):
    i = c.data.split("_")[1]
    a = ads.get(i)
    if not a or not a["m"]:
        return await c.answer("Xato!", show_alert=True)
    a["sold"] = True
    nt = cap_text(a)
    if a["ip"]:
        await bot.edit_message_caption(chat_id=CHANNEL_ID, message_id=a["m"], caption=nt, parse_mode="HTML")
        await c.message.edit_caption(caption=nt, reply_markup=None, parse_mode="HTML")
    else:
        await bot.edit_message_text(chat_id=CHANNEL_ID, message_id=a["m"], text=nt, parse_mode="HTML")
        await c.message.edit_text(text=nt, reply_markup=None, parse_mode="HTML")
    await c.answer("✅ Kanalda yopildi!", show_alert=True)

async def wh(r):
    return web.Response(text="OK")

async def main():
    app = web.Application()
    app.router.add_get("/", wh)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 8080))).start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
