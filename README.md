# Mock Exam Builder

A Claude skill that turns your class materials into a mock exam and practice quizzes, delivered as one HTML file that works offline.

Put your lecture slides, PDFs and notes in a `sources/` folder and ask Claude for a mock midterms or finals exam. You get a single file you can open by double-clicking, with two modes:

- The mock exam covers every topic (100 items by default). Answers stay hidden until you submit, and only mock exams update your mastery.
- Practice works one topic at a time with instant feedback, starting from your weakest areas. It never changes your mastery.

Every question comes from your materials and cites the page it came from. A citation opens the built-in source viewer with the passage highlighted.

> [!NOTE]
> This is a skill for [Claude Code](https://claude.com/claude-code) and Claude apps. Claude follows `SKILL.md` to read the materials, write and check the questions, and run the build scripts, so you don't run any of it by hand.

## What it does

- Writes questions only from the files in `sources/`. Every answer and explanation traces back to a quote from a specific page.
- Uses three formats: single-answer multiple choice, multiple select (scored all or nothing) and true/false.
- Tags each question as Recall, Understand, Apply or Analyze, and breaks your score down by level.
- Tracks mastery per topic (Mastered, Solid, Needs review, Weak) across attempts, with a weakness report. It also lists misconceptions (wrong answers you didn't mark as a guess) and lucky guesses (right answers you did).
- Lets you drag the exam sections into any order, or use the recommended order, weakest topics first.
- Grows with the course: add new materials later and the exam gains new questions and topics without losing saved results.
- Rewrites existing questions at another level or in another format with the `revise-questions` sub-skill.
- Builds a formula sheet with every formula from the materials, each cited to its slide, plus worked problems with step-by-step answers, with the `formula-sheet` sub-skill.
- Keeps everything in one file: styles, scripts, fonts and data are inlined, so nothing loads from the network. It has light and dark themes, a phone layout and a print layout.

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

## Getting started

### Requirements

- [Claude Code](https://claude.com/claude-code) or a Claude app with skills turned on
- [Python 3.8 or later](https://www.python.org/downloads/). The build script uses only the standard library.
- [Playwright](https://playwright.dev/python/) with Chromium, only if you want to run the tests or take screenshots:

```bash
pip install playwright
```

```bash
playwright install chromium
```

### Install the skill

Copy this folder into your personal skills folder so Claude can find it:

```bash
cp -r mock-exam-builder ~/.claude/skills/
```

To share it with a team, put it in `.claude/skills/` inside that project's repository instead.

## Usage

### Build a new exam

Put the class materials in a folder named after the class code:

```text
CSOPESY/
└── sources/
    ├── L02-Processes.pdf
    └── L03-CPU-Scheduling.pptx
```

Then ask Claude:

> Build a mock midterms exam for CSOPESY from the files in sources/.

Claude reads every file in full, asks about the exam length and timer, writes and checks the questions, and saves `CSOPESY/CSOPESY-mock-midterms-exam.html`.

### Update an existing exam

Add the new files to `sources/` and ask:

> I added Lecture 4 to sources/. Update my CSOPESY midterms exam.

New topics get their own section and practice quiz. Existing questions keep their IDs and answers, so saved results carry over. The exam keeps its own look too, because a rebuild swaps in the content only.

### Revise questions

> Make the Recall questions in CPU Scheduling harder.

Claude narrows down which questions you mean (all of them, a topic, a subtopic or one question), shows each one with its choices, and asks what to change: the level, or a sentence you write yourself, and the format. It tells you when one change forces the other, and shows every change before and after for your approval.

### Formula sheet

> Make a formula sheet with worked examples for NSCOM03.

Claude picks the files that teach formulas and writes one section per formula, with the rendered formula, its variables and a citation to the slide. Each section has practice problems whose step-by-step answers stay hidden until you click them. The sheet also gets a card on the exam's home screen.

> [!IMPORTANT]
> Answers in the HTML file are encoded, not encrypted. They're hidden from a quick look and from the page source, but anyone determined can decode them. The intermediate `exam.json` holds the answers in plain text, so it's kept out of the class folder.

## Scripts

Both scripts are in `scripts/`. Claude runs them for you, but you can also run them yourself.

| Command | What it does |
|---|---|
| `python scripts/build.py exam.json --out-dir CSOPESY/` | Checks the questions, then builds a new exam from the templates |
| `python scripts/build.py exam.json --into CSOPESY/<file>.html` | Replaces an existing exam's content and keeps its own styles, runtime and page layout |
| `python scripts/build.py --extract CSOPESY/<file>.html` | Decodes an exam back to `exam.json`, answers included |
| `python scripts/build.py --check-ui CSOPESY/<file>.html` | Reports whether an exam's page layout, styles and runtime still match the skill, without changing anything |
| `python scripts/build.py --lint-only` | Checks the design system for raw colours and pixel font sizes outside the tokens |
| `python scripts/test_exam.py CSOPESY/<file>.html --shots shots/` | Tests a built exam in a headless browser, and optionally saves desktop, phone and dark-theme screenshots |

The build stops on errors, for example a quote that doesn't appear word for word on its cited page, an invalid answer, or section sizes that don't add up to the exam length. It warns about imbalance, such as too many true/false questions or the right answer landing in the same position too often.

## Project structure

```text
mock-exam-builder/
├── SKILL.md                 the skill: rules, workflows and HTML specification
├── revise-questions/        sub-skill for changing an existing question's level and format
├── formula-sheet/           sub-skill for a formula sheet with worked examples
├── templates/               page layout (base.html) and the shared runtime (app.js)
├── design-system/           tokens.css, components.css and the embedded font
├── components/              one reference snippet per UI component
├── examples/
│   ├── finished-exam.html   reference output (42 questions in the bank, 18 per exam)
│   ├── sample-content/      the exam.json that builds it
│   └── screenshots/         reference screenshots of every screen
└── scripts/                 build.py and test_exam.py
```

A new exam looks exactly like `examples/finished-exam.html`, with different content. A change you ask for in one class's exam goes into that exam's file only, never into the skill.

## Try the example

Rebuild the reference exam:

```bash
python scripts/build.py examples/sample-content/exam.json --key SampleKeyForReference2026 --out examples/finished-exam.html
```

Then test it:

```bash
python scripts/test_exam.py examples/finished-exam.html
```

Open `examples/finished-exam.html` in a browser to try it.
