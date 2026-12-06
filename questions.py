import re
from pathlib import Path


def parse(path):
    with open(path, encoding="KOI8-R") as file:
        text = file.read()
    quiz = {}
    for block in text.split("\n\n"):
        block = block.strip()
        if block.startswith("Вопрос"):
            question = block.split("\n", 1)[1]
        elif block.startswith("Ответ"):
            quiz[question] = block.split("\n", 1)[1]
    return quiz


def load_quiz(directory):
    quiz = {}
    for path in Path(directory).glob("*.txt"):
        for question, answer in parse(path).items():
            if "(pic:" in question or "(aud:" in question:
                continue
            quiz[question] = answer
    return quiz


def normalize(answer):
    answer = re.sub(r"\([^)]*\)", "", answer)
    return answer.split(".")[0].strip().lower()
