import os
import random
import re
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


def norm(answer):
    answer = re.sub(r"\([^)]*\)", "", answer)
    return answer.split(".")[0].strip().lower()


def handle(update, context, db):
    text = update.message.text
    if text == "Новый вопрос":
        question = random.choice(list(quiz))
        db.set(update.message.chat_id, question)
        update.message.reply_text(question)
        return
    question = db.get(update.message.chat_id)
    if question not in quiz:
        update.message.reply_text("Сначала нажми «Новый вопрос»")
        return
    if norm(text) == norm(quiz[question]):
        update.message.reply_text(
            "Правильно! Поздравляю! Для следующего вопроса нажми «Новый вопрос»"
        )
    else:
        update.message.reply_text("Неправильно… Попробуешь ещё раз?")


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
        MessageHandler(Filters.text & ~Filters.command, partial(handle, db=db))
    )
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()