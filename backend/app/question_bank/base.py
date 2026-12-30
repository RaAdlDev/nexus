
def right(text: str) -> tuple:
    return (text, True, "", "", [])


def wrong(text: str, misconception: str, feedback: str) -> tuple:

    return (text, False, feedback, "", [misconception])


def initial(code: str, difficulty: int, prompt: str, explanation: str, hint: str, *options: tuple) -> dict:

    return {"code": code, "difficulty": difficulty, "prompt": prompt, "explanation": explanation,
            "hints": [hint], "options": list(options)}


def follow_up(code: str, family: str, difficulty: int, prompt: str, explanation: str, hint: str, *options: tuple) -> dict:

    question = initial(code, difficulty, prompt, explanation, hint, *options)
    return question | {"role": "confirmation", "confirms_family": family}
