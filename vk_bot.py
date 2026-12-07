import argparse
import os
import random

import redis
import vk_api as vk
from dotenv import load_dotenv
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.longpoll import VkEventType, VkLongPoll
from vk_api.utils import get_random_id

from answers import normalize
from quiz_loader import load_quiz


def keyboard():
    kb = VkKeyboard(one_time=False)
    kb.add_button("Новый вопрос", color=VkKeyboardColor.POSITIVE)
    kb.add_button("Сдаться", color=VkKeyboardColor.NEGATIVE)
    kb.add_line()
    kb.add_button("Мой счет", color=VkKeyboardColor.PRIMARY)
    return kb.get_keyboard()


def send(vk_api, user_id, text):
    vk_api.messages.send(
        user_id=user_id,
        message=text,
        random_id=get_random_id(),
        keyboard=keyboard(),
    )


def user_key(user_id):
    return f"vk-{user_id}"


def new_question(event, vk_api, db, questions):
    question = random.choice(questions)
    db.set(user_key(event.user_id), question)
    send(vk_api, event.user_id, question)


def give_up(event, vk_api, db, quiz, questions):
    question = db.get(user_key(event.user_id))
    if question and question in quiz:
        send(vk_api, event.user_id, f"Правильный ответ: {quiz[question]}")
    new_question(event, vk_api, db, questions)


def check_answer(event, vk_api, db, quiz):
    question = db.get(user_key(event.user_id))
    if not question or question not in quiz:
        send(vk_api, event.user_id, "Нажми «Новый вопрос»")
    elif normalize(event.text) == normalize(quiz[question]):
        send(
            vk_api,
            event.user_id,
            "Правильно! Поздравляю! "
            "Для следующего вопроса нажми «Новый вопрос»",
        )
    else:
        send(vk_api, event.user_id, "Неправильно… Попробуешь ещё раз?")


def main():
    parser = argparse.ArgumentParser(description="VK-бот для викторины")
    parser.add_argument(
        "--questions",
        default="quiz-questions",
        help="папка с файлами вопросов",
    )
    args = parser.parse_args()

    load_dotenv()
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

    vk_session = vk.VkApi(token=os.environ["VK_TOKEN"])
    vk_api = vk_session.get_api()
    longpoll = VkLongPoll(vk_session)

    for event in longpoll.listen():
        if event.type != VkEventType.MESSAGE_NEW or not event.to_me:
            continue
        if event.text == "Новый вопрос":
            new_question(event, vk_api, db, questions)
        elif event.text == "Сдаться":
            give_up(event, vk_api, db, quiz, questions)
        else:
            check_answer(event, vk_api, db, quiz)


if __name__ == "__main__":
    main()
