import os
import random
import re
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

from questions import quiz

KEYBOARD = [["Новый вопрос", "Сдаться"], ["Мой счет"]]


class State(Enum):
    QUESTION = 1
    ANSWER = 2


def start(update, context):
    update.message.reply_text(
        "Привет! Я бот для викторин!",
        reply_markup=ReplyKeyboardMarkup(KEYBOARD, resize_keyboard=True),
    )
    return State.QUESTION


def norm(answer):
    answer = re.sub(r"\([^)]*\)", "", answer)
    return answer.split(".")[0].strip().lower()


def handle_new_question_request(update, context, db):
    question = random.choice(list(quiz))
    db.set(update.message.chat_id, question)
    update.message.reply_text(question)
    return State.ANSWER


def handle_give_up(update, context, db):
    question = db.get(update.message.chat_id)
    if question and question in quiz:
        update.message.reply_text(f"Правильный ответ: {quiz[question]}")
    return handle_new_question_request(update, context, db)


def handle_solution_attempt(update, context, db):
    question = db.get(update.message.chat_id)
    if not question or question not in quiz:
        update.message.reply_text("Нажми «Новый вопрос»")
        return State.QUESTION
    if norm(update.message.text) == norm(quiz[question]):
        update.message.reply_text(
            "Правильно! Поздравляю! Для следующего вопроса нажми «Новый вопрос»"
        )
        return State.QUESTION
    update.message.reply_text("Неправильно… Попробуешь ещё раз?")
    return State.ANSWER


def main():
    load_dotenv()
    token = os.environ["TOKEN"]
    db = redis.Redis(
        host=os.getenv("REDIS_HOST"),
        port=int(os.getenv("REDIS_PORT")),
        password=os.getenv("REDIS_PASSWORD"),
        decode_responses=True,
        protocol=2,
    )
    updater = Updater(token, use_context=True)
    conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            MessageHandler(
                Filters.regex("^Новый вопрос$"),
                partial(handle_new_question_request, db=db),
            ),
        ],
        states={
            State.QUESTION: [
                MessageHandler(
                    Filters.regex("^Новый вопрос$"),
                    partial(handle_new_question_request, db=db),
                )
            ],
            State.ANSWER: [
                MessageHandler(
                    Filters.regex("^Новый вопрос$"),
                    partial(handle_new_question_request, db=db),
                ),
                MessageHandler(
                    Filters.regex("^Сдаться$"),
                    partial(handle_give_up, db=db),
                ),
                MessageHandler(
                    Filters.text & ~Filters.command,
                    partial(handle_solution_attempt, db=db),
                ),
            ],
        },
        fallbacks=[CommandHandler("start", start)],
    )
    updater.dispatcher.add_handler(conv)
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()