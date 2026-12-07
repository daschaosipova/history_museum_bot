import re


def normalize(answer):
    answer = re.sub(r"\([^)]*\)", "", answer)
    return answer.split(".")[0].strip().lower()
