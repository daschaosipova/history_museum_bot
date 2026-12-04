import os

from dotenv import load_dotenv
from telegram.ext import CommandHandler, Filters, MessageHandler, Updater

load_dotenv()


def start(update, context):
    update.message.reply_text("Здравствуйте")


def echo(update, context):
    update.message.reply_text(update.message.text)


def main():
    updater = Updater(os.getenv("TOKEN"), use_context=True)
    updater.dispatcher.add_handler(CommandHandler("start", start))
    updater.dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, echo))
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()