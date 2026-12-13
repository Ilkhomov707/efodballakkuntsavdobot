import telebot
from telebot import types

bot = telebot.TeleBot("9039265398:AAEkaTkIJ-zAliUJ8jbJ781w0xj0n3qetpo")

elonlar = []

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("📋 E'lonlarni ko'rish")
    btn2 = types.KeyboardButton("➕ Tekin e'lon berish")
    btn3 = types.KeyboardButton("👨‍💻 Admin")
    markup.add(btn1, btn2, btn3)
    bot.send_message(message.chat.id, "Assalomu alaykum! eFootball tekin e'lonlar botiga xush kelibsiz!", reply_markup=markup)

@bot.message_handler(content_types=['text'])
def text_handler(message):
    if message.text == "📋 E'lonlarni ko'rish":
        if len(elonlar) == 0:
            bot.send_message(message.chat.id, "Hozircha e'lonlar yo'q. Birinchi bo'lib tekin e'lon bering!")
        else:
            matn = "🔥 So'nggi e'lonlar:\n\n" + "\n\n➖➖➖➖➖➖\n\n".join(elonlar[-10:])
            bot.send_message(message.chat.id, matn)
            
    elif message.text == "➕ Tekin e'lon berish":
        msg = bot.send_message(message.chat.id, "Akkaunt haqida ma'lumot yozing (Coin soni, o'yinchilar, narxi va Telegram usernamingiz):")
        bot.register_next_step_handler(msg, elon_qabul)
        
    elif message.text == "👨‍💻 Admin":
        bot.send_message(message.chat.id, "Admin bilan aloqa: @sizning_useringiz")

def elon_qabul(message):
    if message.text in ["📋 E'lonlarni ko'rish", "➕ Tekin e'lon berish", "👨‍💻 Admin"]:
        text_handler(message)
        return
    elonlar.append(message.text)
    bot.send_message(message.chat.id, "✅ E'loningiz tekinga joylandi! Boshqalar endi 'E'lonlarni ko'rish' tugmasi orqali ko'rishlari mumkin.")

bot.polling(none_stop=True)
