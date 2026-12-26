"""
evals/sitting/ — the owner's blind sitting over a step's finished blind runs (CLAUDE_V3 §3.1 and §3.4; the S-15 spec,
definition 16; AC-6 to AC-8). Before any score exists the owner judges against the photos every place where most of a
model's runs read otherwise than ds@v2, item01's five spans once more, and every event that could fail a setup alone;
the answers may correct ds@v2, and the scoring (evals/decision/) starts only once each card has one.

  cards.py      a card, all that the page gets of a place or an event, and what its answers mean, which never leaves
                memory; what looks alike is one reading, and the readings' order is drawn from the plan's seed
  places.py     the fields and the stretches of a page's words that are read otherwise
  events.py     the looped, translated and summarised pages
  search.py     both over the stored runs, as cards in reading order
  answers.py    the cards' file and the save log, in the raw/ folder of the step's first finished run
  settle.py     what the answers settle: the values changed, the events judged none, the readings accepted
  corrected.py  ds@v2.1, only if a value changed
  page.py       the page on this computer, with views.py and page.css
  __main__.py   the commands: find, serve, write and count

No card, page, printed line or saved line names a model, a setup, a run of one, a draft, or which reading is ds@v2's.
"""

CARDS_NAME, ANSWERS_NAME = "cards.json", "answers.jsonl"
# item01's five spans, on which the two drafts of the references differ and the scorers charge, by the kit's unit ids:
# shown again whatever a model reads, and the only places where "cannot tell" accepts every reading shown (decision 2
# of CLAUDE_V3_HISTORY_2026Q4.md [DOC r57]).
SHOWN_AGAIN = tuple(f"item01/abstract1.jpg/text/{number}" for number in range(1, 6))


class SittingError(ValueError):
    """What keeps the sitting from being held or ended; names a step, a run, a file or a card's code, never a value."""
