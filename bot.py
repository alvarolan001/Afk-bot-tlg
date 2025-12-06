import telebot
from telebot.types import Message
import time

TOKEN = "8235361956:AAE2AlebsaodqAbKzq7TknHkIBnQrxJ5uQE"
bot = telebot.TeleBot(TOKEN)

# Diccionario para guardar usuarios AFK
afk_users = {}   # user_id: timestamp

def tiempo_fuera(timestamp):
    diff = int(time.time() - timestamp)
    horas = diff // 3600
    minutos = (diff % 3600) // 60
    segundos = diff % 60

    t = []
    if horas > 0: t.append(f"{horas}h")
    if minutos > 0: t.append(f"{minutos}m")
    if segundos > 0: t.append(f"{segundos}s")

    return " ".join(t)

# Detecta cuando alguien pone "brb"
@bot.message_handler(func=lambda m: True)
def manejar_mensajes(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    texto = message.text.lower() if message.text else ""

    # Si el usuario está AFK y escribe algo → dejar de estar AFK
    if user_id in afk_users and "brb" not in texto:
        inicio = afk_users[user_id]
        del afk_users[user_id]
        bot.reply_to(
            message,
            f"[@{username}] está en línea de nuevo, tiempo fuera: {tiempo_fuera(inicio)}"
        )
        return

    # Activar AFK
    if "brb" in texto:
        afk_users[user_id] = time.time()
        bot.reply_to(message, f"[@{username}] está AFK")
        return

    # Revisar si el mensaje menciona a un usuario AFK
    if message.reply_to_message:
        mencionado = message.reply_to_message.from_user.id
        mencionado_username = message.reply_to_message.from_user.username

        if mencionado in afk_users:
            bot.reply_to(
                message,
                f"[@{mencionado_username}] está AFK desde hace {tiempo_fuera(afk_users[mencionado])}"
            )
            return

    # Menciones manuales @username
    if message.entities:
        for entidad in message.entities:
            if entidad.type == "mention":
                mencion = message.text[entidad.offset: entidad.offset + entidad.length]
                if mencion.startswith("@"):
                    nombre = mencion[1:]

                    # Buscar AFK por username
                    for uid, stamp in afk_users.items():
                        u = bot.get_chat(uid)
                        if u.username == nombre:
                            bot.reply_to(
                                message,
                                f"[@{nombre}] está AFK desde hace {tiempo_fuera(stamp)}"
                            )
                            return

# Mantener bot activo
bot.infinity_polling()