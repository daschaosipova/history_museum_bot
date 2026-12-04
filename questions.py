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


quiz = parse("quiz-questions/aaron16.txt")
print(len(quiz))