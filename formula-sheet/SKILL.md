---
name: "formula-sheet"
description: "Build or update a formula sheet with worked examples for a class that has a mock exam built by mock-exam-builder: one companion HTML page with a quick-reference table and constants per source file, a section per formula (rendered math, variable list, optional formula triangle, citation to the slide) and step-by-step practice problems with hidden answers, linked from the exam's home screen. Use it whenever the user wants a formula sheet, cheat sheet, equation reference, solved examples or worked problems for a class, even if they don't name the skill."
---

# Formula Sheet

A sub-skill of **mock-exam-builder** (the parent folder). It makes one companion page, `<ClassCode>/<ClassCode>-<NN-NN> Formulas.html` (e.g. `NSCOM03-02-03-04 Formulas.html`, the numbers being the source files it covers), next to the exam, and adds a card for it on the exam's home screen. It never changes the exam's questions.

Everything in the parent `SKILL.md` still applies, in particular **build rule 0** (the skill folder is read-only; all work happens in the class folder), **non-negotiable rules 1–3** (scope lock, citations, the materials' own terminology), and the **Folder structure**. Below, `<skill>` means the parent `mock-exam-builder/` folder.

Reference build: the NSCOM03 sheet at https://github.com/aq7zo/NSCOM03-midterms-mock-exam (`NSCOM03-02-03-04 Formulas.html`, screenshot `screenshots/formulas.png`). `template.html` in this folder is distilled from it.

## 1. Find the class and the material

1. Find the exam the same way as the parent's Step 0. A formula sheet needs the exam: its styles are copied from it and it links back to it. If no exam exists, build one first (ask).
2. Pick the covered files: the source files in the exam's coverage that **teach formulas** (equations, unit conversions, computed quantities). Skip files that are only definitions. If unsure, list the candidates and ask.
3. Read each covered file completely (parent step 1 rules). Note every formula with its slide/page, the variable definitions and units the material gives, and every worked example the material shows.

## 2. Plan each source file ("deck")

One deck per source file, in course order, id `d<NN>` (from the file's number, else `d1`, `d2`…). Per deck:

- **Formula sections:** one per formula, or per tight family the material teaches together (Nyquist + Shannon, propagation + transmission time). Course order. Section ids are short, unique across the whole page (`freq`, `nyq`, `pcm`).
- **Quick reference table:** one row per section: linked name, the formula, slide/page numbers.
- **Constants and units callout:** only constants, prefixes and conversions the material states or its problems need.
- **Problems:** at least 2 per section, more where the material has more variants. Mix: the material's own worked example (reworded numbers), the same formula solved for another variable, and one that chains with an earlier formula or compares two cases (BPSK vs QPSK). Number them per deck (`Problem 1`, `Problem 2`…).

**Scope lock for formulas:** a formula, variable meaning, unit or constant appears only if the material states it. Use the material's symbols and names even where textbooks differ. If two files disagree, use neither and flag it. Don't add derivations the material doesn't show.

**Formula triangle** (`<div class="tri" data-t data-l data-r>`): only for a formula of the shape `t = l × r` (or `l = t / r`), e.g. `1 = f × T`, `d = v × t`. `data-cap` overrides its caption.

## 3. Write the math

- TeX inside the page: inline `\( … \)`, display `\[ … \]`. MathJax renders it.
- Work in answers uses `\begin{aligned} … \end{aligned}`, one step per line: the formula, the substitution with units, the result with units. Units in `\text{}` after `\ `.
- Check every answer by computing it (run the numbers in Python), including rounding. Round the way the material does; otherwise 2–3 significant figures, and say "≈".
- Add a `feedback__body` line only when it teaches something: why two answers differ, a common slip.

## 4. Fill the template

Copy `formula-sheet/template.html` to the class folder and fill its slots (listed in its header comment):

- `{{styles}}`: the **first `<style>` block of the exam file, copied verbatim**, so the sheet matches the exam's look, including the project's own UI changes. Don't take `design-system/` directly.
- `{{deck_options}}` / `{{decks}}`: follow the commented examples in the template exactly: markup, class names and order. Delete the example comments.
- The footer is fixed ("Built by Mock Exam Builder", the same line as the exam). Text you write (lecture labels, card descriptions, takeaways) follows the parent's UI text rules: no middle dots or em dashes, so `Lecture 02: Physical Communication Layer`, not `Lecture 02 · …`.
- Only classes from the exam's styles plus the sheet's own `<style>` block. No inline styles.
- Citations: `sources/<file, URL-encoded>#page=N` for PDFs; for PPTX/DOCX the same link without the anchor. Location words as in `components/citation.html` (`slide 7`, `slides 6–7`, `p. 12`).

Last, make the sheet work offline: `python <skill>/formula-sheet/inline_mathjax.py "<sheet>.html"`. It replaces the template's MathJax `<script src>` with the bundled copy in `formula-sheet/mathjax/` (same pinned 3.2.2, adds ~2 MB), so the page makes no external requests. Never read or paste that file yourself.

## 5. Link it from the exam

Add a card to the exam's home screen, under **Practice by topic** and above **Browse sources** (the smaller cards beside the Mock exam block). This is a project change (parent build rule 6), so edit the exam file's inlined runtime, not `templates/app.js`. Find the line rendering the `data-action="picker"` entry card and add after it:

```js
h += '<a class="card card--interactive entry" href="<file name, URL-encoded>"><span class="card__title">Formula sheet &amp; examples</span>' +
  '<span class="card__desc">Formulas from the lectures, with step-by-step examples.</span></a>';
```

Use this description as written for every course; it stays true when lectures are added later.

`build.py --into` keeps the runtime, so the card survives later content rebuilds. `--check-ui` will now report the runtime as `DIFFER`; that's expected.

## 6. Before replying

- Every answer was computed (step 3), and every citation points to a file in `sources/`.
- The exam's home screen has the new card, and the sheet's Back link and title point to the exam.
- MathJax is inlined: the sheet has no `<script src=` pointing to cdnjs.

## Updating an existing sheet

New source files with formulas → add a deck (option + panel). New formulas in a covered file → add sections, quick-reference rows and problems. Keep existing section ids so links stay valid. Edit the file in place; don't refill the template, which would drop the project's changes. Edit with targeted replacements, never by reading the whole file: an inlined sheet holds ~2 MB of MathJax. An older sheet that still loads MathJax from cdnjs: run `inline_mathjax.py` on it.

## Reply

Say where the sheet is, which files it covers, the number of formula sections and problems per deck, and anything the material leaves unclear or contradictory. Don't paste problem answers.
