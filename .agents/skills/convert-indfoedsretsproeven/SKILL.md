---
name: convert-indfoedsretsproeven
description: Convert an exported Danish Indfødsretsprøven question paper and its official retteark into a Sphinx Quizdown practice test.
---

# Convert an Indfødsretsprøven

Use this skill when asked to turn a text-exported citizenship test into a
practice quiz. Work from **both** the question paper and its matching official
answer key (retteark); the questions alone do not identify correct answers.
Ask for the missing export if either is unavailable. Do not guess answers.

## Workflow

1. Identify the two UTF-8 text exports and the requested output path. Confirm
   the date and expected question count in the paper against the answer key.
   The usual path is `source/tests/YYYY.MM.rst`. Do not modify the exports or
   overwrite an existing quiz without the user's permission.
2. From the repository root, run the bundled standard-library-only converter:

   ```sh
   python3 .agents/skills/convert-indfoedsretsproeven/convert.py \
     resources/QUESTION-PAPER.txt resources/ANSWER-KEY.txt \
     source/tests/YYYY.MM.rst
   ```

   It accepts the numbered-question / `A:`, `B:`, `C:` format and numbered
   letter pairs in the supplied example exports. It validates matching dates,
   the paper's stated question count, contiguous numbering, choices and
   answer-key coverage before creating a new output file. It refuses to
   overwrite files. If the export has a different layout or is incomplete,
   inspect and resolve it using the original paper and official answer key;
   never invent missing text or answers. If the source is ambiguous, ask the
   user. Do not bypass a validation failure without resolving its cause.
3. Review the **entire** generated quiz against both exports, in order. Check
   each question, option, and marked answer, including line wrapping, special
   characters, numbers, dates and any page breaks. The converter normalizes
   whitespace, but cannot detect every PDF extraction error. Preserve the
   original wording and historical answers; do not modernize them. Ensure no
   examples, section headings, page headers/footers or irrelevant instructions
   appear as questions, and that practice starts with question 1.
4. Confirm the title/date, `Hjælpemidler` and `Tid` match the paper; all
   questions are present exactly once and in source order; and each has two or
   three choices in source order with exactly one `[x]`, matching the key.
   Match `source/tests/2023.11.rst` for the directive and Quizdown configuration.
   If the source structure differs, retain its legitimate choices rather than
   silently discarding them and explain any necessary manual adjustment.
5. Run `git diff --check` and, when available,
   `.venv/bin/sphinx-build -M html source build`. Report the question count,
   answer-key verification, output location, and validation results. If a
   build is unavailable or fails, report that rather than claiming success.
   Update `source/tests/index.rst` only if the user requests publication or
   integration. Do not change unrelated files.

For changes to the converter itself, run:

```sh
python3 -m unittest discover -s .agents/skills/convert-indfoedsretsproeven -p 'test_*.py'
```
