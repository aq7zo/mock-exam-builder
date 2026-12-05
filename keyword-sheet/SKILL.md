---
name: "keyword-sheet"
description: "Build or update a two-column Word (.docx) keyword sheet for memorizing before a multiple-choice exam, from a class's sources/ folder and its mock exam built by mock-exam-builder: key terms, look-alike pairs that make good distractors, and subject-specific sections (people and a master timeline for history, protocols and acronyms for networking, formulas for math), saved next to the exam. Use it whenever the user wants a keyword sheet, key terms reviewer, memorization sheet, cheat sheet or two-column Word reviewer for an MCQ exam in any subject, even if they don't name the skill. Not for general note summaries."
---

# Keyword Sheet

A sub-skill of **mock-exam-builder** (the parent folder). It makes one Word file, `<ClassCode>-<term>-keywords.docx` (e.g. `CSOPESY-midterms-keywords.docx`), of short entries a student memorizes before a multiple-choice exam. It never changes the exam.

Everything in the parent `SKILL.md` still applies. In particular:
- **Build rule 0:** the skill folder is read-only.
- **Non-negotiable rules 1–3:** scope lock, every entry traceable to a page, the materials' own terminology.
- **Folder structure:** class code and exam term.
- **UI text rules:** no middle dots or em dashes in the sheet (`Lecture 2: Processes`, not `Lecture 2 · Processes`).

Below, `<skill>` means the parent `mock-exam-builder/` folder. Run Python as `python3 -X utf8` (or `python -X utf8` on Windows) so slide text with symbols prints without encoding errors.

## Where things go

- **The sheet** is saved in the same directory as the course's exam HTML, wherever that is: an exam at `<dir>/CSOPESY-mock-midterms-exam.html` gets `<dir>/CSOPESY-midterms-keywords.docx`. With no exam, use the directory that holds `sources/`.
- **Working files** (`exam.json`, the content file, PDFs for the render check) go in a temp folder outside the class folder: the session scratchpad, or the OS temp directory. Don't create a `work/` folder in the class folder, and don't rely on one surviving from an earlier session. `exam.json` contains the answers.

Nothing else needs to be kept. The question bank and page text come from the exam HTML, and the sheet's own content comes from the .docx (`build.py --extract`).

## 1. Find the class and the material

Find the exam the same way as the parent's Step 0. If both midterms and finals exist and the request doesn't say which, ask.

- **An exam exists:** its manifest is the coverage. Decode it fresh, never from a leftover file:
  `python3 <skill>/scripts/build.py --extract <dir>/<file>.html > <temp>/exam.json`
  Its `source_pages` holds every covered page's text, keyed by file then page. That's the text to read; don't extract the slides again.
- **No exam:** read `sources/` following the parent's step 1 rules, and settle the term and coverage following its folder rules. Say in the reply that the coverage check was skipped because there's no exam.

## 2. Read everything

Read every covered page completely before writing any entry. Skip title, attendance, icebreaker and "lesson objectives" slides. Note where pages disagree with each other (different numbers, dates, definitions, classifications): those go under Don't Confuse.

## 3. Pick the sections

Every unit starts with **Key Terms** and ends with **Don't Confuse**. In between, add only the sections the material supports, in the same order in every unit, and skip any that would be empty. Starting points:

| Subject | Sections |
|---|---|
| History, social sciences | People, Timeline, Laws, Treaties & Documents |
| Networking, CS, IT | Protocols & Standards, Ports & Numbers, Layers & Models, Algorithms, Formulas, Commands & Syntax, Acronyms |
| Math, physics, engineering | Formulas, Units & Constants, Theorems |
| Biology, chemistry, health | Structures & Functions, Processes, Classifications |
| Business, economics, law | Frameworks & Models, Cases, Rules & Thresholds |
| Languages, literature | Authors & Works, Literary Devices, Vocabulary |

For another subject, choose sections from what a multiple-choice question could hinge on. Say which sections you picked in the reply.

**What earns an entry:** terms, names (role plus the act they're tested on), numbers, dates, formulas, acronyms, rules with their conditions, firsts and lasts, and which item belongs to which category. Leave out narrative and causes explained at length.

**Don't Confuse is the most valuable section.** One line per pair or group that would make a good distractor: similar acronyms, formulas that differ by one term, two rules or laws with similar names, people who share a surname, events close in date, overlapping definitions. Say what tells them apart. When pages contradict each other, record both versions here with their locations; don't pick one.

- Each side of a comparison is a short phrase, not one word. `SJF vs. SRTF: nonpreemptive vs. preemptive` is fine, but `Compiler vs. linker vs. loader: makes object files, joins them into an executable, puts it in memory` beats `object files vs. one executable vs. into memory`.
- Include the problem/fix pairs and the call pairs the material teaches together, such as starvation vs. aging and fork() vs. exec().

## 4. Write the content file

Write `<temp>/<ClassCode>-<term>-keywords.txt`. `example-content.txt` in this folder is a complete worked example (the CSOPESY sample). Format:

```
# Lecture 3: CPU Scheduling          unit heading, in the course's own word (Lecture, Module, Chapter)
## Key Terms                         subheading
- **Term**: definition               bullet
  - sub-point                        two-space indent, one level only
```

**Wording: clear first, then short.**
- Each entry is one line that makes sense on its own, usually 8 to 20 words. Say what the term is or does, not just what group it belongs to.
- A student should never need to look up a term the sheet already lists. If an entry names things (a list of services, states, fields, queues, types), give each one its own sub-bullet with a short explanation. A bare list of names is not enough.
- Keep the material's own terminology and add no facts the material doesn't state. Adding clarity means rewording what the slides say, not bringing in outside knowledge.
- Bold the key word, plus at most the single most testable fact in the definition (a year, a number, a name).

**Punctuation:** no semicolons. Join ideas with commas or "and", or move the second idea into a sub-point. Write `Its problem is starvation, fixed by aging`, not `Problem: starvation; solution: aging`. The content file should contain no `;` at all.

**Sequences:** anything the material presents as ordered steps gets one numbered sub-bullet per step. The parent entry is just the bold concept name and a colon, like any other entry, with no "in order" or other lead-in. Start each sub-bullet with its number. Never put two steps on one line.

```
- **Context switch**:
  - 1 save the old process's state in its PCB
  - 2 load the new process's state from its PCB
```

A sequence nested under another entry uses `- **Steps**:` as its parent line. Sub-points go only one level deep, so the numbered steps follow it at the same level:

```
- **Context switch**: the CPU moves from one process to another
  - **Steps**:
  - 1 save the old process's state in its PCB
  - 2 load the new process's state from its PCB
```

This covers things like the boot process, dispatcher steps, the instruction-execution cycle, the life cycle of an I/O request, address translation, page-fault handling, copy-on-write and page replacement. It also covers cause-and-effect chains the material describes step by step, such as the thrashing spiral. Before building, scan for sub-points that chain several numbers or several actions together, and split them.

**Other entry types:**
- Spanish, Filipino or other non-English terms: write the term first, then the English meaning in parentheses if the material gives one.
- **Timeline** entries put the date in bold first, so the build can sort them: `- **Aug 23, 1896**: event`. A subheading named exactly `Timeline` feeds the **Master Timeline** the build adds at the end: every timeline entry from every unit sorted by date and tagged with its unit (`(L3)`), exact duplicates removed. Entries whose date it can't read go last.
- **Formulas** stay on one line in plain text or Unicode (`v = d / t`, `speedup ≤ 1 / S`, `x₁ + x²`). Write sub- and superscripts as Unicode characters: the build enlarges them in their own runs and keeps the line height unchanged. Define each symbol the formula uses in its own sub-point.
- **Acronyms:** each entry says what the thing is or does, as far as the material allows: `- **ELF**: the binary format for Linux`, not just the expansion. `- **TCP**: Transmission Control Protocol, a reliable, connection-oriented protocol`. Expand only as far as the material does.

**Outside facts:** before building, reread the file for anything the material doesn't say: first names or middle initials it never gives, acronym expansions it never spells out, years you inferred, formula variants from other textbooks. Remove them.

## 5. Build

```
python3 <skill>/keyword-sheet/build.py <temp>/<content>.txt --out <dir>/<ClassCode>-<term>-keywords.docx --title "<ClassCode> <Term>: Key Words"
```

The output: 8.5 × 13 in pages (`--page folio`, the default; also `legal`, `letter`, `a4`), 0.5 in margins, a real two-column section with a separator line, Courier New (`--font` to change), body 11 pt, subheadings 12 pt bold, unit headings 13 pt bold with a bottom rule, built-in bullets, headings kept with the next line, and a "Built by Mock Exam Builder" footer linking to the GitHub repo, like the exam's.

The script checks its own output: a valid file, two columns, and that `--extract` gives the content back. A round-trip error almost always means an unbalanced `**` on the line it prints.

## 6. Check

- **Self-review (before rendering):** reread the whole content file once and fix:
  - entries that only name something without explaining it,
  - remaining semicolons (`grep -n ";" <temp>/<content>.txt` should print nothing),
  - sequences or chains packed into one line,
  - Don't Confuse sides that are single words.

  Then rebuild and run the coverage check again.
- **Coverage (only when there's an exam):**
  `python3 <skill>/keyword-sheet/build.py --coverage <temp>/<content>.txt <temp>/exam.json`
  It lists items whose correct answer (the stem, for True/False) has fewer than half its words on the sheet. Read each one. If the fact is truly missing, add it; if it's there in other words, leave it. Rebuild after adding.
- **Fidelity:** pick 15 entries at random and find each in `source_pages`. Fix any that don't match what the page says.
- **Render:** convert to PDF and look at page 1, a middle page and the last page. Two columns flowing into each other, bold headings, no heading alone at the bottom of a column.
  - LibreOffice: `soffice --headless --convert-to pdf <file>.docx`.
  - Windows without LibreOffice: Word through PowerShell COM. `$w = New-Object -ComObject Word.Application; $d = $w.Documents.Open($docx, $false, $true); $d.ComputeStatistics(2)` gives the page count, `$d.ExportAsFixedFormat($pdf, 17)` writes the PDF, then `$d.Close($false); $w.Quit()`.
  - Turn pages into images with `pdftoppm`, or with PyMuPDF (`pymupdf.open(pdf)[i].get_pixmap(dpi=70).save(png)`) if it's missing.

## 7. Leave it in git

Never add the sheet to `.gitignore`. A repo may ignore `sources/` because the slides are the instructor's property, but the sheet is the skill's own output, like the exam and the formula sheet, so it gets committed with them.

## Updating an existing sheet

New lectures, fixes or a different exam term: start from the sheet, not from scratch, so the student's own edits survive.

```
python3 <skill>/keyword-sheet/build.py --extract <dir>/<sheet>.docx > <temp>/<content>.txt
```

`--extract` reads the document's text, headings, bullet levels and bold, so wording changed in Word is kept. Formatting changed in Word is not, except the font, which you carry over by hand. Mention any other formatting the rebuild resets.

1. **See what the student changed.** Compare the extracted text with the previous content file, if one is still around. Keep their edits, and follow any pattern they show (for example, splitting steps) everywhere else on the sheet.
2. **Keep their font.** Read the fonts from `word/document.xml` (the `w:ascii` values of `w:rFonts`). If the student switched fonts, pass that font with `--font` on every rebuild.
3. **Back up their version.** Before overwriting the .docx, copy it to the temp folder, and tell them where the backup is.
4. Edit the content file, rebuild over the same .docx, and run the checks again.

Regenerate from the sources only when the user asks.

## Reply

Say where the sheet is, its page count, the sections picked and why, entries per unit, what the coverage check added (or that it was skipped and why), and every contradiction found between pages.
