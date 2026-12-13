import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from telebot import types

class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot ishlayapti!")

def run_web():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), SimpleHandler)
    server.serve_forever()

threading.Thread(target=run_web, daemon=True).start()

bot = telebot.TeleBot("9039265398:AAEkaTkIJ-zAliUJ8jbJ781w0xj0n3qetpo")

KANAL_ID = "@KANALINGIZ_USERI"

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("➕ Kanalga tekin e'lon berish")
    btn2 = types.KeyboardButton("👨‍💻 Admin")
    markup.add(btn1, btn2)
    bot.send_message(message.chat.id, "Assalomu alaykum! E'loningizni kanalga mutlaqo tekin joylashtirishingiz mumkin!", reply_markup=markup)

@bot.message_handler(content_types=['text'])
def text_handler(message):
    if message.text == "➕ Kanalga tekin e'lon berish":
        msg = bot.send_message(message.chat.id, "Akkaunt haqida ma'lumot yozing (Coin soni, o'yinchilar, narxi va usernamingiz):")
        bot.register_next_step_handler(msg, kanalga_joylash)
        
    elif message.text == "👨‍💻 Admin":
        bot.send_message(message.chat.id, "Admin bilan aloqa: @sizning_useringiz")

def kanalga_joylash(message):
    if message.text in ["➕ Kanalga tekin e'lon berish", "👨‍💻 Admin"]:
        text_handler(message)
        return
    try:
        elon_matni = f"🔥 **YANGI E'LON (TEKIN)**\n\n{message.text}\n\n👉 E'lon berish: @efootball_uz_shop_bot"
        bot.send_message(KANAL_ID, elon_matni)
        bot.send_message(message.chat.id, "✅ E'loningiz kanalga muvaffaqiyatli va tekinga joylandi!")
    except Exception:
        bot.send_message(message.chat.id, "❌ Xatolik! Bot kanalga admin qilinmagan yoki kanal useri noto'g'ri.")

bot.polling(none_stop=True)
