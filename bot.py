import os
import random
from functools import partial

import redis
from dotenv import load_dotenv
from telegram import ReplyKeyboardMarkup
from telegram.ext import CommandHandler, Filters, MessageHandler, Updater

from questions import quiz

KEYBOARD = [["Новый вопрос", "Сдаться"], ["Мой счет"]]


def start(update, context):
    update.message.reply_text(
        "Привет! Я бот для викторин!",
        reply_markup=ReplyKeyboardMarkup(KEYBOARD, resize_keyboard=True),
    )


def echo(update, context, db):
    if update.message.text == "Новый вопрос":
        question = random.choice(list(quiz))
        db.set(update.message.chat_id, question)
        update.message.reply_text(question)
    else:
        update.message.reply_text(update.message.text)


def main():
    load_dotenv()
    token = os.getenv("TOKEN")
    db = redis.Redis(
        host=os.getenv("REDIS_HOST"),
        port=int(os.getenv("REDIS_PORT")),
        password=os.getenv("REDIS_PASSWORD"),
        decode_responses=True,
        protocol=2,
    )
    updater = Updater(token, use_context=True)
    updater.dispatcher.add_handler(CommandHandler("start", start))
    updater.dispatcher.add_handler(
        MessageHandler(Filters.text & ~Filters.command, partial(echo, db=db))
    )
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()