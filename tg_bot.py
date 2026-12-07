import argparse
import os
import random
from enum import Enum
from functools import partial

import redis
from dotenv import load_dotenv
from telegram import ReplyKeyboardMarkup
from telegram.ext import (
    CommandHandler,
    ConversationHandler,
    Filters,
    MessageHandler,
    Updater,
)

from answers import normalize
from quiz_loader import load_quiz

KEYBOARD = [["Новый вопрос", "Сдаться"], ["Мой счет"]]


class State(Enum):
    QUESTION = 1
    ANSWER = 2


def chat_key(chat_id):
    return f"tg-{chat_id}"


def start(update, context):
    update.message.reply_text(
        "Привет! Я бот для викторин!",
        reply_markup=ReplyKeyboardMarkup(KEYBOARD, resize_keyboard=True),
    )
    return State.QUESTION


def new_question(update, context, db, questions):
    question = random.choice(questions)
    db.set(chat_key(update.message.chat_id), question)
    update.message.reply_text(question)
    return State.ANSWER


def give_up(update, context, db, quiz, questions):
    question = db.get(chat_key(update.message.chat_id))
    if question and question in quiz:
        update.message.reply_text(f"Правильный ответ: {quiz[question]}")
    return new_question(update, context, db, questions)


def check_answer(update, context, db, quiz):
    question = db.get(chat_key(update.message.chat_id))
    if not question or question not in quiz:
        update.message.reply_text("Нажми «Новый вопрос»")
        return State.QUESTION
    if normalize(update.message.text) == normalize(quiz[question]):
        update.message.reply_text(
            "Правильно! Поздравляю! "
            "Для следующего вопроса нажми «Новый вопрос»"
        )
        return State.QUESTION
    update.message.reply_text("Неправильно… Попробуешь ещё раз?")
    return State.ANSWER


def main():
    parser = argparse.ArgumentParser(description="Telegram-бот для викторины")
    parser.add_argument(
        "--questions",
        default="quiz-questions",
        help="папка с файлами вопросов",
    )
    args = parser.parse_args()

    load_dotenv()
    tg_token = os.environ["TG_TOKEN"]
    db = redis.Redis(
        host=os.environ["REDIS_HOST"],
        port=int(os.environ["REDIS_PORT"]),
        password=os.getenv("REDIS_PASSWORD"),
        decode_responses=True,
        protocol=2,
    )
    db.ping()

    quiz = load_quiz(args.questions)
    if not quiz:
        raise SystemExit(f"Не найдено вопросов в папке {args.questions}")

    questions = tuple(quiz)
    new = partial(new_question, db=db, questions=questions)
    give = partial(give_up, db=db, quiz=quiz, questions=questions)
    check = partial(check_answer, db=db, quiz=quiz)
    updater = Updater(tg_token, use_context=True)
    conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            MessageHandler(Filters.regex("^Новый вопрос$"), new),
        ],
        states={
            State.QUESTION: [
                MessageHandler(Filters.regex("^Новый вопрос$"), new),
            ],
            State.ANSWER: [
                MessageHandler(Filters.regex("^Новый вопрос$"), new),
                MessageHandler(Filters.regex("^Сдаться$"), give),
                MessageHandler(Filters.text & ~Filters.command, check),
            ],
        },
        fallbacks=[CommandHandler("start", start)],
    )
    updater.dispatcher.add_handler(conv)
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
