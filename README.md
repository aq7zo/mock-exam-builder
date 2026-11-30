# mock-exam-builder

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/format-Agent%20Skill-informational.svg)](SKILL.md)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-informational.svg)](https://www.python.org/downloads/)

An agent skill that turns a course's learning materials into a mock exam and per-topic practice quizzes, delivered as one HTML file that works offline.

You put the lecture slides, PDFs and notes in a `sources/` folder and ask your AI agent for a mock midterms or finals exam. The agent reads every file, writes questions drawn only from that material, checks each one against the page it cites, and builds a single file students open by double-clicking.

The skill is written in the open `SKILL.md` format, so it isn't tied to one assistant. Any agent that can read files and run a Python script can use it.

## Features

- Questions come only from the files in `sources/`. Every answer and explanation is backed by a quote from a specific page or slide, and the build rejects a quote that isn't on its cited page.
- The mock exam covers every topic (100 items by default) and reveals answers only after submission. Only mock exams update mastery.
- Practice quizzes cover one topic at a time with instant feedback, starting from the weakest areas. Practice never changes mastery.
- Three formats: single-answer multiple choice, multiple select (scored all or nothing) and true/false.
- Each question is tagged Recall, Understand, Apply or Analyze, and results break the score down by level.
- Mastery is tracked per topic (Mastered, Solid, Needs review, Weak) across attempts, with a weakness report, a study plan, misconceptions and lucky guesses.
- Students choose the section order, or take the recommended order with the weakest topics first.
- Every citation opens a built-in source viewer with the quoted passage highlighted.
- New materials can be added later. The exam gains questions and topics without losing saved results.
- Styles, scripts, the font and the data are inlined, so nothing loads from the network. Light and dark themes, phone layout and print layout are included.

## Screenshots

| Home | Section order |
|:---:|:---:|
| <img src="examples/screenshots/11-home-history.png" alt="Home screen with topic mastery and mock exam history" width="420"> | <img src="examples/screenshots/02-order.png" alt="Choosing the section order before a mock exam" width="420"> |
| **Mock exam** | **Results** |
| <img src="examples/screenshots/03-exam.png" alt="A question in the mock exam with the question navigator" width="420"> | <img src="examples/screenshots/06b-results-top.png" alt="Results with score, section breakdown and weakness report" width="420"> |
| **Practice feedback** | **Sources** |
| <img src="examples/screenshots/09-practice-feedback.png" alt="Practice question with feedback and a citation" width="420"> | <img src="examples/screenshots/07-sources.png" alt="Source viewer with the cited passage highlighted" width="420"> |

| Dark theme | Phone, light | Phone, dark |
|:---:|:---:|:---:|
| <img src="examples/screenshots/d-dark-home.png" alt="Home screen in the dark theme" width="300"> | <img src="examples/screenshots/m-light-exam.png" alt="Mock exam question on a phone" width="160"> | <img src="examples/screenshots/m-dark-drawer.png" alt="Question navigator drawer on a phone in the dark theme" width="160"> |

Every screen, including full-length results pages, is in [`examples/screenshots/`](examples/screenshots/).

## Requirements

- An AI agent that supports skills, or can be pointed at a `SKILL.md` file, and can read PDF, PPTX and DOCX files and run commands.
- [Python 3.8 or later](https://www.python.org/downloads/). `scripts/build.py` uses only the standard library, so there is nothing to install.

Students need only a web browser to use the finished exam.

## Installation

Put the `mock-exam-builder` folder where your agent loads skills from.

### Claude Code

Clone it into your personal skills folder:

```bash
git clone https://github.com/aq7zo/mock-exam-builder.git ~/.claude/skills/mock-exam-builder
```

### Other agents

Copy the folder into your agent's skills directory if it has one. Otherwise, tell the agent to read `mock-exam-builder/SKILL.md` and follow it.

## Usage

Put the course materials in a folder named after the course code:

```text
COURSE/
└── sources/
    ├── L01-Algorithms-Complexity-and-Problem-Solving.pdf
    └── L02-Probability-Distributions-and-Inference.pptx
```

Then ask your agent in plain language.

| You ask | The agent |
|---|---|
| Build a mock midterms exam for COURSE from the files in sources/. | Reads every file in full, asks for the exam length and timer, writes and checks the questions, and saves `COURSE/COURSE-mock-midterms-exam.html`. |
| I added Lecture 3 to sources/. Update my COURSE midterms exam. | Adds new topics as new sections and practice quizzes. Existing questions keep their IDs and answers, so saved results carry over, and the exam keeps its own look. |
| Make the Recall questions in Probability Distributions harder. | Uses the `revise-questions` sub-skill to narrow the selection, propose rewrites at another level or in another format, and show each change for approval. |
| Make a formula sheet with worked examples for COURSE. | Uses the `formula-sheet` sub-skill to build a page with every formula, cited to its slide, and practice problems with step-by-step answers. |

### Sub-skills

Two smaller skills live inside this one, each in its own folder with its own `SKILL.md`. You don't install them separately: the main `SKILL.md` sends the agent to the right one when your request matches, and both follow the main skill's rules (questions only from `sources/`, citations to the page, the skill folder left untouched).

| Sub-skill | Use it to | Example request | What you get |
|---|---|---|---|
| [`revise-questions`](revise-questions/SKILL.md) | Change questions in an exam that already exists | Turn the True/False questions in Topic 2 into multiple select. | The agent picks the questions (all, a topic, a subtopic or one question), shows each with its choices, and rewrites it at another level (Recall, Understand, Apply, Analyze) or in another format. Every change is shown before and after for your approval, and the exam is rebuilt in place, keeping its look and saved results. |
| [`formula-sheet`](formula-sheet/SKILL.md) | Add a formula sheet to a course that has an exam | Make a formula sheet with worked examples for COURSE. | A companion page next to the exam with a quick-reference table and constants per source file, one section per formula with its variables and a citation to the slide, and practice problems whose step-by-step answers stay hidden until clicked. A card for it appears on the exam's home screen. |

The formula sheet renders its maths with MathJax, loaded from a CDN. It's the only part of the project that needs a connection; offline, formulas show as TeX source unless MathJax is saved into the page.

> [!IMPORTANT]
> Answers in the HTML file are encoded, not encrypted. They're hidden from a quick look and from the page source, but someone determined can decode them. The intermediate `exam.json` holds the answers in plain text, so the skill keeps it out of the course folder.

## How it works

1. The agent reads every file in `sources/` and maps each topic, subtopic and concept to the pages that teach it.
2. It writes the question bank as `exam.json`, with a verbatim supporting quote for every answer.
3. `scripts/build.py` checks the bank (quotes, answers, section sizes, balance) and builds the HTML file from the templates and design system in this repository.
4. The agent checks the result and tells you what it built, which files it covered and anything the material left unclear.

The build stops on errors, such as a quote that isn't word for word on its cited page, an invalid answer, or section sizes that don't add up to the exam length. It warns about imbalance, such as too many true/false questions or the right answer landing in the same position too often.

## Build script

The agent runs `scripts/build.py` for you. You can also run it yourself.

| Command | What it does |
|---|---|
| `python scripts/build.py exam.json --out-dir COURSE/` | Checks the questions, then builds a new exam |
| `python scripts/build.py exam.json --into COURSE/<file>.html` | Replaces an existing exam's content and keeps its own styles, runtime and page layout |
| `python scripts/build.py --extract COURSE/<file>.html` | Decodes an exam back to `exam.json`, answers included |
| `python scripts/build.py --check-ui COURSE/<file>.html` | Reports whether an exam's layout, styles and runtime still match the skill, without changing anything |

## Repository layout

```text
mock-exam-builder/
├── SKILL.md                 the skill: rules, workflows and HTML specification
├── revise-questions/        sub-skill: change an existing question's level or format
├── formula-sheet/           sub-skill: formula sheet with worked examples
├── templates/               page layout (base.html) and the shared runtime (app.js)
├── design-system/           tokens.css, components.css and the embedded font
├── components/              one reference snippet per UI component
├── examples/
│   ├── finished-exam.html   reference output (42 questions in the bank, 18 per exam)
│   ├── sample-content/      the exam.json that builds it
│   └── screenshots/         reference screenshots of every screen
└── scripts/
    ├── build.py             checks the question bank and builds the exam
    └── test_exam.py         browser test used when changing the skill itself
```

Every new exam looks like `examples/finished-exam.html` with different content. A change you ask for in one course's exam goes into that exam's file only, never into the skill.

## Try the example

Build the reference exam and open it in a browser:

```bash
python scripts/build.py examples/sample-content/exam.json --key SampleKeyForReference2026 --out examples/finished-exam.html
```

## Contributing

Changes to the templates, design system or runtime are checked with `scripts/test_exam.py`, which drives the reference exam in a headless browser and can save fresh screenshots. It needs [Playwright](https://playwright.dev/python/) with Chromium. Building and using exams doesn't.

## License

[MIT](LICENSE). The embedded font, Cal Sans Text UI, is under the SIL Open Font License, and the icons are from Lucide under the ISC License. See [LICENSE](LICENSE) for both notices.
