import glob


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


quiz = {}
for path in glob.glob("quiz-questions/*.txt"):
    for question, answer in parse(path).items():
        if "(pic:" not in question and "(aud:" not in question:
            quiz[question] = answer