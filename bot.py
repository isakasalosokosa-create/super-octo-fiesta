import telebot
from telebot import types
import time
import sqlite3

TOKEN = "8631725881:AAFW8uvcgs5gWxsnHNv-z_ybj3EN_GeKw1U"
bot = telebot.TeleBot(TOKEN)

user_data = {}
admin_temp = {}  # временное хранилище для текста рассылки

# ID администратора
ADMIN_ID = 7810887250

# ===== БАЗА ДАННЫХ =====
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY
        )
    ''')
    conn.commit()
    conn.close()

def add_user(user_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
    conn.commit()
    conn.close()

def get_all_users():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT user_id FROM users')
    users = cursor.fetchall()
    conn.close()
    return [user[0] for user in users]

def get_user_count():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM users')
    count = cursor.fetchone()[0]
    conn.close()
    return count

init_db()

# ===== СТАРТ =====
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    add_user(user_id)  # добавляем пользователя в базу
    
    photo = open('Start.jpg', 'rb')

    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(
        types.InlineKeyboardButton("📢 Перейти в канал", callback_data="channel"),
        types.InlineKeyboardButton("👥 Купить подписчиков", callback_data="buy"),
        types.InlineKeyboardButton("🤖 Статистика", callback_data="stats"),
        types.InlineKeyboardButton("👑 Админ панель", callback_data="admin_panel")
    )

    bot.send_photo(
        message.chat.id,
        photo,
        caption=f"""👾 CHEVIP 👾

💎 Добро пожаловать

Привет, {message.from_user.first_name} 👋

━━━━━━━━━━━━━━━
🚀 Быстро  
🛍️ Дёшево  
❗ Без обмана  
━━━━━━━━━━━━━━━

👇 Выбери действие 👇""",
        reply_markup=kb
    )

# ===== ОБРАБОТКА ВСЕХ КНОПОК =====
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    user_id = call.message.chat.id

    # ===== ПОДТВЕРЖДЕНИЕ РАССЫЛКИ =====
    if call.data == "confirm_announce":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "🚫 Доступ запрещен", show_alert=True)
            return
        
        announce_text = admin_temp.get(user_id, "")
        
        if not announce_text:
            bot.send_message(user_id, "❌ Нет текста для рассылки")
            return
        
        # Отправляем всем пользователям
        users = get_all_users()
        success = 0
        fail = 0
        
        bot.send_message(user_id, "📡 Начинаю рассылку...")
        
        for uid in users:
            try:
                bot.send_message(uid, f"📢 ОБЪЯВЛЕНИЕ 📢\n\n{announce_text}")
                success += 1
                time.sleep(0.05)
            except:
                fail += 1
        
        bot.send_message(user_id, f"✅ Мы отправили всем пользователям это сообщение 📡\n\n📊 Успешно: {success}\n❌ Ошибок: {fail}")
        
        # Очищаем временные данные
        if user_id in admin_temp:
            del admin_temp[user_id]
        
        # Возвращаем в админ панель
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            types.InlineKeyboardButton("📢 Объявить", callback_data="announce"),
            types.InlineKeyboardButton("📊 Статистика бота", callback_data="bot_stats"),
            types.InlineKeyboardButton("⬅️ Назад", callback_data="back")
        )
        bot.send_message(user_id, f"🚀 Здравствуйте, админ! Что хотите?", reply_markup=kb)
        return

    elif call.data == "cancel_announce":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "🚫 Доступ запрещен", show_alert=True)
            return
        
        if user_id in admin_temp:
            del admin_temp[user_id]
        
        bot.send_message(user_id, "✅ Хорошо, мы отменили это 😯")
        
        # Возвращаем в админ панель
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            types.InlineKeyboardButton("📢 Объявить", callback_data="announce"),
            types.InlineKeyboardButton("📊 Статистика бота", callback_data="bot_stats"),
            types.InlineKeyboardButton("⬅️ Назад", callback_data="back")
        )
        bot.send_message(user_id, f"🚀 Здравствуйте, админ! Что хотите?", reply_markup=kb)
        return

    # ===== КАНАЛ =====
    if call.data == "channel":
        msg = bot.send_message(user_id, "📢 Загружаем 0%")

        for i in range(10, 101, 10):
            time.sleep(0.3)
            bot.edit_message_text(f"📢 Загружаем {i}%", user_id, msg.message_id)

        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            types.InlineKeyboardButton("🚀 Зайти", url="https://t.me/CheVipOfficial"),
            types.InlineKeyboardButton("⬅️ Назад", callback_data="back")
        )

        bot.send_message(user_id, "👾 УСПЕШНО 👾\n\n👇 Нажми кнопку 👇", reply_markup=kb)

    # ===== НАЗАД =====
    elif call.data == "back":
        start(call.message)

    # ===== СТАТИСТИКА =====
    elif call.data == "stats":
        bot.send_message(user_id, "🤖 Пользователей: 0")

    # ===== АДМИН ПАНЕЛЬ =====
    elif call.data == "admin_panel":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "🚫 Вы не админ чтобы открыть это🚫", show_alert=True)
            return
        
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            types.InlineKeyboardButton("📢 Объявить", callback_data="announce"),
            types.InlineKeyboardButton("📊 Статистика бота", callback_data="bot_stats"),
            types.InlineKeyboardButton("⬅️ Назад", callback_data="back")
        )
        
        bot.send_message(user_id, f"🚀 Здравствуйте, админ! Что хотите?", reply_markup=kb)

    # ===== ОБЪЯВИТЬ =====
    elif call.data == "announce":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "🚫 Доступ запрещен", show_alert=True)
            return
        
        msg = bot.send_message(user_id, "📢 Напишите сюда любой текст 📢")
        bot.register_next_step_handler(msg, get_announce_text)

    # ===== СТАТИСТИКА БОТА =====
    elif call.data == "bot_stats":
        if user_id != ADMIN_ID:
            bot.answer_callback_query(call.id, "🚫 Доступ запрещен", show_alert=True)
            return
        
        user_count = get_user_count()
        bot.send_message(user_id, f"📊 Статистика бота:\n\n👥 Всего пользователей: {user_count}")

    # ===== ПОКУПКА =====
    elif call.data == "buy":
        photo = open('plat.jpg', 'rb')

        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            types.InlineKeyboardButton("🎬 ЮТУБ", callback_data="yt"),
            types.InlineKeyboardButton("🎵 ТИК ТОК", callback_data="tt"),
            types.InlineKeyboardButton("📸 ИНСТА", callback_data="inst"),
            types.InlineKeyboardButton("✈️ ТЕЛЕГРАМ", callback_data="tg")
        )

        bot.send_photo(user_id, photo, caption="👇 выбери платформу 👇", reply_markup=kb)

    # ===== ПЛАТФОРМА =====
    elif call.data in ["yt", "tt", "inst", "tg"]:
        user_data[user_id] = {"platform": call.data}

        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            types.InlineKeyboardButton("👥 Подписчики", callback_data="sub"),
            types.InlineKeyboardButton("👀 Просмотры", callback_data="view"),
            types.InlineKeyboardButton("❤️ Лайки", callback_data="like")
        )

        bot.send_message(user_id, "👇 выбери услугу 👇", reply_markup=kb)

    # ===== УСЛУГА =====
    elif call.data in ["sub", "view", "like"]:
        user_data[user_id]["service"] = call.data

        photo = open('kol.jpg', 'rb')

        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(
            types.InlineKeyboardButton("100", callback_data="100"),
            types.InlineKeyboardButton("500", callback_data="500"),
            types.InlineKeyboardButton("2500", callback_data="2500"),
            types.InlineKeyboardButton("5000", callback_data="5000"),
            types.InlineKeyboardButton("✍️ Своё", callback_data="custom")
        )

        bot.send_photo(user_id, photo, caption="👇 выбери количество 👇", reply_markup=kb)

    # ===== КОЛИЧЕСТВО =====
    elif call.data.isdigit():
        user_data[user_id]["amount"] = call.data
        send_result(user_id)

    elif call.data == "custom":
        msg = bot.send_message(user_id, "✍️ Введи количество")
        bot.register_next_step_handler(msg, custom_amount)

# ===== ПОЛУЧЕНИЕ ТЕКСТА ДЛЯ РАССЫЛКИ =====
def get_announce_text(message):
    user_id = message.chat.id
    
    if user_id != ADMIN_ID:
        return
    
    admin_temp[user_id] = message.text
    
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("✅ Да", callback_data="confirm_announce"),
        types.InlineKeyboardButton("❌ Нет", callback_data="cancel_announce")
    )
    
    bot.send_message(user_id, f"📢 Текст для рассылки:\n\n{message.text}\n\nВы хотите точно отправить?", reply_markup=kb)

# ===== СВОЁ =====
def custom_amount(message):
    user_id = message.chat.id

    if not message.text.isdigit():
        bot.send_message(user_id, "❌ Введи только число")
        return

    user_data[user_id]["amount"] = message.text
    send_result(user_id)

# ===== ФИНАЛ =====
def send_result(user_id):
    data = user_data[user_id]

    platform = {
        "yt": "ютуб",
        "tt": "тик ток",
        "inst": "инста",
        "tg": "телеграм"
    }[data["platform"]]

    service = {
        "sub": "подписчики",
        "view": "просмотры",
        "like": "лайки"
    }[data["service"]]

    amount = data["amount"]

    text = f"""📦 ВАШ ЗАКАЗ

━━━━━━━━━━━━━━━
🌐 Платформа: {platform}
💬 Услуга: {service}
👥 Количество: {amount}
━━━━━━━━━━━━━━━

👇 нажми чтобы скопировать 👇
`Я выбрал {platform} {service} {amount} сколько стоит?`"""

    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("📩 Менеджер", url="https://t.me/SkweezyEr"),
        types.InlineKeyboardButton("⬅️ В меню", callback_data="back")
    )

    bot.send_message(user_id, text, parse_mode="Markdown", reply_markup=kb)

# ===== ЗАПУСК =====
print("Бот запущен...")
bot.infinity_polling()