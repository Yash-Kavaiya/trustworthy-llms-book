# Trustworthy LLMs — The Complete Course

A 431-page study book by **Yash Kavaiya**. It follows the public lecture series
[*Trustworthy LLMs*](https://www.youtube.com/playlist?list=PLLag4LsaGPVI) from the
**LCS2 group at IIT Delhi**, one lecture at a time.

**Download the PDF:** [latest release](../../releases/tag/latest). GitHub Actions rebuilds it on every push to `main`.

![cover](cover.png)

## Contents

The book has 28 chapters in nine parts:

| Part | Chapters | Lectures |
|---|---|---|
| Foundations: Language Models and Transformers | 0–5 | Trailer, Lec 01–05 |
| Privacy | 6–8 | Lec 06–08 |
| Security and Robustness | 9–10 | Lec 09, 11 |
| Bias and Fairness | 11–13 | Lec 12–14 |
| Watermarking | 14–15 | Lec 15–16 |
| Uncertainty | 16–19 | Lec 17–20 |
| Hallucination | 20–22 | Lec 21–23 |
| Interpretability | 23–26 | Lec 24, 26, 25, 27 |
| Wrap-up | 27 | Lec 28 |

Lec 10 and Lec 29 are not in the public playlist, so the book does not cover them.
Chapters 24 and 25 take Lec 26 before Lec 25. The playlist uses that order, and so does the content of the two lectures.

Each chapter is written from the full automatic English captions of its lecture. Every chapter has:

- learning objectives;
- section-level timestamped links back to the video;
- TikZ/PGFPlots diagrams and charts, drawn only from numbers stated in the lecture or on its slides;
- one illustration;
- curated slide crops;
- Q&A, exercises and solutions.

## Credits

The course and its ideas belong to its instructors:

- Tanmoy Chakraborty (IIT Delhi), who leads the course
- Mausam (IIT Delhi)
- Sourish Dasgupta (DA-IICT)
- Dinesh Raghu, Gaurav Pandey and Yatin Nandwani (IBM Research)
- Anwoy Chatterjee (LCS2), for the causal-abstraction lecture

The slides reproduced in the book belong to their authors. This is an independent study companion, not an official course text.

## Building locally

```bash
cd book
for i in 1 2 3; do pdflatex -interaction=nonstopmode Trustworthy-LLMs-The-Complete-Course.tex; done
```

The build needs a full TeX Live installation (TeX Gyre fonts, pgfplots, tcolorbox, fontawesome5).
`src/` holds the chapter sources, and `tools/` holds the scripts that render them into `book/chapters/` (`render.py`, `assemble.py`) and run the QA checks (`qa.py`, `tickscan.py`).
Raw videos, captions, frames and metadata are deliberately left out of the repository.
