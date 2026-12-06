import os
import random
import re

import redis
import vk_api as vk
from dotenv import load_dotenv
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.longpoll import VkEventType, VkLongPoll
from vk_api.utils import get_random_id

from questions import quiz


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


def norm(answer):
    answer = re.sub(r"\([^)]*\)", "", answer)
    return answer.split(".")[0].strip().lower()


def new_question(event, vk_api, db):
    question = random.choice(list(quiz))
    db.set(event.user_id, question)
    send(vk_api, event.user_id, question)


def give_up(event, vk_api, db):
    question = db.get(event.user_id)
    if question and question in quiz:
        send(vk_api, event.user_id, f"Правильный ответ: {quiz[question]}")
    new_question(event, vk_api, db)


def check_answer(event, vk_api, db):
    question = db.get(event.user_id)
    if not question or question not in quiz:
        send(vk_api, event.user_id, "Нажми «Новый вопрос»")
    elif norm(event.text) == norm(quiz[question]):
        send(
            vk_api,
            event.user_id,
            "Правильно! Поздравляю! "
            "Для следующего вопроса нажми «Новый вопрос»",
        )
    else:
        send(vk_api, event.user_id, "Неправильно… Попробуешь ещё раз?")


def main():
    load_dotenv()
    db = redis.Redis(
        host=os.getenv("REDIS_HOST"),
        port=int(os.getenv("REDIS_PORT")),
        password=os.getenv("REDIS_PASSWORD"),
        decode_responses=True,
        protocol=2,
    )
    vk_session = vk.VkApi(token=os.getenv("VK_TOKEN"))
    vk_api = vk_session.get_api()
    longpoll = VkLongPoll(vk_session)

    for event in longpoll.listen():
        if event.type == VkEventType.MESSAGE_NEW and event.to_me:
            if event.text == "Новый вопрос":
                new_question(event, vk_api, db)
            elif event.text == "Сдаться":
                give_up(event, vk_api, db)
            else:
                check_answer(event, vk_api, db)


if __name__ == "__main__":
    main()
