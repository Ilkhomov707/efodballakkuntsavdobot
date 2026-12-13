import telebot
from telebot import types

bot = telebot.TeleBot("9039265398:AAEkaTkIJ-zAliUJ8jbJ781w0xj0n3qetpo")

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("⚽ Akkauntlar")
    btn2 = types.KeyboardButton("🪙 Coin sotib olish")
    btn3 = types.KeyboardButton("👨‍💻 Admin bilan aloqa")
    markup.add(btn1, btn2, btn3)
    bot.send_message(message.chat.id, "Assalomu alaykum! eFootball do‘koniga xush kelibsiz!", reply_markup=markup)

@bot.message_handler(content_types=['text'])
def text_handler(message):
    if message.text == "⚽ Akkauntlar":
        bot.send_message(message.chat.id, "Hozirda sotuvda bor akkauntlar:\n1. 3000 Coinli akkaunt - 35 000 so‘m\nSotib olish uchun adminga yozing.")
    elif message.text == "🪙 Coin sotib olish":
        bot.send_message(message.chat.id, "Coin narxlari:\n1000 Coin - 90 000 so‘m\n2000 Coin - 175 000 so‘m")
    elif message.text == "👨‍💻 Admin bilan aloqa":
        bot.send_message(message.chat.id, "Admin: @sizning_useringiz")

bot.polling(none_stop=True)
