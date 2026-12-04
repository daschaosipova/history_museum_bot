import os
import random

from dotenv import load_dotenv
from telegram import ReplyKeyboardMarkup
from telegram.ext import CommandHandler, Filters, MessageHandler, Updater

from questions import quiz

load_dotenv()

KEYBOARD = [["Новый вопрос", "Сдаться"], ["Мой счет"]]


def start(update, context):
    update.message.reply_text(
        "Привет! Я бот для викторин!",
        reply_markup=ReplyKeyboardMarkup(KEYBOARD, resize_keyboard=True),
    )


def echo(update, context):
    if update.message.text == "Новый вопрос":
        update.message.reply_text(random.choice(list(quiz)))
    else:
        update.message.reply_text(update.message.text)


def main():
    updater = Updater(os.getenv("TOKEN"), use_context=True)
    updater.dispatcher.add_handler(CommandHandler("start", start))
    updater.dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, echo))
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()