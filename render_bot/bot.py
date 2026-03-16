import telebot
from telebot import types
from flask import Flask, request
import os
import threading
import time
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Токен из переменных окружения (на Render добавим позже)
TOKEN = os.environ.get('TELEGRAM_TOKEN')
if not TOKEN:
    logger.error("TELEGRAM_TOKEN не найден в переменных окружения!")
    TOKEN = '8755254198:AAHgtPXO2l9GPF8N4TAsaZloU4NbY35MZDg'  # временно для теста

bot = telebot.TeleBot(TOKEN)

# Создаём Flask приложение для health check
app = Flask(__name__)

# Клавиатуры
def main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row('🛒 Сделать заказ')
    keyboard.row('📞 Контакты', 'ℹ️ О нас')
    return keyboard

def categories_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row('💨 Одноразки')
    keyboard.row('🧪 Жидкости')
    keyboard.row('🤍 Снюсы')
    keyboard.row('🔙 Назад')
    return keyboard

# Старт
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "👋 Добро пожаловать в Vape Zone!\nВыберите действие:",
        reply_markup=main_keyboard()
    )

# Обработка всех сообщений
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    text = message.text
    
    if text == '🛒 Сделать заказ':
        bot.send_message(message.chat.id, "Выберите категорию:", reply_markup=categories_keyboard())
    
    elif text == '💨 Одноразки':
        bot.send_message(
            message.chat.id,
            "🍉 Elf Bar 600 (Арбуз) - 890₽\n"
            "🍇 Elf Bar 600 (Виноград) - 890₽\n"
            "💙 HQD Cuvie (Мята) - 750₽\n\n"
            "Напишите название товара для заказа"
        )
    
    elif text == '🧪 Жидкости':
        bot.send_message(
            message.chat.id,
            "🥭 Bad Drip (Лагуна) - 590₽\n"
            "🍓 Dinner Lady (Клубника) - 650₽\n\n"
            "Напишите название товара для заказа"
        )
    
    elif text == '🤍 Снюсы':
        bot.send_message(
            message.chat.id,
            "❄️ Siberia - 400₽\n"
            "🌿 Lyft - 380₽\n\n"
            "Напишите название товара для заказа"
        )
    
    elif text == '📞 Контакты':
        bot.send_message(
            message.chat.id,
            "📱 Телефон: +7 (999) 123-45-67\n"
            "📍 Адрес: ул. Примерная, д. 1"
        )
    
    elif text == 'ℹ️ О нас':
        bot.send_message(
            message.chat.id,
            "Vape Zone — с 2023 года. Только оригиналы!"
        )
    
    elif text == '🔙 Назад':
        bot.send_message(message.chat.id, "Главное меню:", reply_markup=main_keyboard())
    
    elif any(word in text for word in ['Elf', 'HQD', 'Bad', 'Dinner', 'Siberia', 'Lyft']):
        bot.send_message(
            message.chat.id,
            f"✅ {text} добавлен в корзину!\nОформить заказ: /start"
        )
    
    else:
        bot.send_message(message.chat.id, "Используйте кнопки меню")

# Flask route для health check
@app.route('/')
def home():
    return "Бот работает!"

@app.route('/health')
def health():
    return "OK", 200

# Функция запуска бота в отдельном потоке
def run_bot():
    logger.info("Запуск бота...")
    bot.infinity_polling(timeout=60, long_polling_timeout=30)

if __name__ == "__main__":
    # Запускаем бота в фоновом потоке
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Запускаем Flask сервер
    port = int(os.environ.get('PORT', 5000))
    logger.info(f"Запуск Flask на порту {port}")
    app.run(host='0.0.0.0', port=port)