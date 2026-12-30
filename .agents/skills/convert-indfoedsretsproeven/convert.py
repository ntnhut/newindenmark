#!/usr/bin/env python3
"""Convert the supported question and answer-key text exports to Quizdown."""

import argparse
from pathlib import Path
import re
import sys


MONTHS = (
    "januar", "februar", "marts", "april", "maj", "juni",
    "juli", "august", "september", "oktober", "november", "december",
)
DATE = re.compile(
    r"\b(\d{1,2})\.\s+(" + "|".join(MONTHS) + r")\s+(\d{4})\b",
    re.IGNORECASE,
)
QUESTION = re.compile(r"(?m)^[ \t]*(\d+)\.[ \t]+")
CHOICE = re.compile(r"(?<!\S)([A-Z]):[ \t]*")


def normalize(text: str) -> str:
    return " ".join(text.split())


def exam_date(text: str) -> tuple[str, str, str]:
    match = DATE.search(text)
    if not match:
        raise ValueError("Could not find an exam date in one of the exports.")
    day, month, year = match.groups()
    return str(int(day)), month.lower(), year


def parse_answers(text: str) -> list[str]:
    start = re.search(r"(?m)^[ \t]*1(?:[ \t]+[ABC])?[ \t]*$", text)
    if not start:
        raise ValueError("Could not find the start of the numbered answer key.")
    tokens = text[start.start():].split()
    if len(tokens) % 2:
        raise ValueError("Answer key must contain numbered letter pairs.")
    answers = []
    for index in range(0, len(tokens), 2):
        number, answer = tokens[index:index + 2]
        if number != str(len(answers) + 1) or answer not in ("A", "B", "C"):
            raise ValueError(f"Invalid or out-of-order answer-key pair: {number} {answer}")
        answers.append(answer)
    return answers


def parse_questions(text: str) -> list[tuple[str, list[str]]]:
    lines = []
    for line in text.splitlines():
        if re.match(r"^\s*\d+\s*·\s*Indfødsretsprøven\s*·", line):
            continue
        if re.match(r"^\s*Spørgsmål\s+\d+\s*[-–]\s*\d+", line):
            continue
        lines.append(line)
    cleaned = "\n".join(lines)
    matches = list(QUESTION.finditer(cleaned))
    first = next((index for index, match in enumerate(matches) if match.group(1) == "1"), None)
    if first is None:
        raise ValueError("Could not find question 1.")
    matches = matches[first:]
    questions = []
    for index, match in enumerate(matches):
        number = int(match.group(1))
        if number != index + 1:
            raise ValueError(f"Expected question {index + 1}, found {number}.")
        end = matches[index + 1].start() if index + 1 < len(matches) else len(cleaned)
        body = cleaned[match.end():end]
        choices = list(CHOICE.finditer(body))
        labels = [choice.group(1) for choice in choices]
        if labels not in (["A", "B"], ["A", "B", "C"]):
            raise ValueError(f"Question {number} has invalid answer labels: {labels}")
        prompt = normalize(body[:choices[0].start()])
        options = [
            normalize(body[choice.end():choices[i + 1].start() if i + 1 < len(choices) else len(body)])
            for i, choice in enumerate(choices)
        ]
        if not prompt or not all(options):
            raise ValueError(f"Question {number} has an empty question or answer.")
        questions.append((prompt, options))
    return questions


def convert(paper: str, key: str) -> str:
    day, month, year = exam_date(paper)
    if (day, month, year) != exam_date(key):
        raise ValueError("Question paper and answer key dates do not match.")
    count = re.search(r"består\s+af\s+(\d+)\s+spørgsmål", paper, re.IGNORECASE)
    if not count:
        raise ValueError("Could not find the stated question count in the paper.")
    metadata = []
    for label in ("Hjælpemidler", "Tid"):
        match = re.search(rf"(?m)^\s*{label}:[ \t]*([^\r\n]+)", paper)
        if not match:
            raise ValueError(f"Could not find {label} in the paper.")
        metadata.append(f"{label}: {normalize(match.group(1))}")

    questions = parse_questions(paper)
    answers = parse_answers(key)
    if len(questions) != int(count.group(1)) or len(answers) != len(questions):
        raise ValueError(
            f"Question count mismatch: paper states {count.group(1)}, "
            f"parsed {len(questions)} questions and {len(answers)} answers."
        )

    title = f"Indfødsretsprøven {year} {month.capitalize()}"
    output = [
        title, "=" * 42, "", metadata[0], "", metadata[1], "", "", "",
        ".. quizdown::", "", "    ---", "    primary_color: orange",
        "    secondary_color: lightgray", "    text_color: black",
        "    shuffle_questions: false", "    shuffle_answers: false", "    ---",
    ]
    for number, ((prompt, options), answer) in enumerate(zip(questions, answers), 1):
        correct = ord(answer) - ord("A")
        if correct >= len(options):
            raise ValueError(f"Answer {answer} for question {number} does not exist.")
        output.extend(["", f"    ## {prompt}"])
        for index, option in enumerate(options):
            mark = "x" if index == correct else " "
            output.append(f"    {index + 1}. [{mark}] {option}")
    return "\n".join(output) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path, help="UTF-8 question-paper text export")
    parser.add_argument("key", type=Path, help="UTF-8 answer-key text export")
    parser.add_argument("output", type=Path, help="new .rst file; existing files are not overwritten")
    args = parser.parse_args()
    try:
        result = convert(
            args.paper.read_text(encoding="utf-8-sig"),
            args.key.read_text(encoding="utf-8-sig"),
        )
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            output.write(result)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Conversion failed: {error}", file=sys.stderr)
        return 1
    print(f"Created {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
