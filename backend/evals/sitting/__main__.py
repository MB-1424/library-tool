"""
evals/sitting/__main__.py — the blind sitting's commands (the S-15 spec, definition 16), in backend/, on the Mac that
keeps the runs' raw/ folders; none makes a call or needs a key (R-11, R-19):

  .venv/bin/python -X warn_default_encoding -m evals.sitting find --step S-15    makes the cards and counts them
  .venv/bin/python -X warn_default_encoding -m evals.sitting serve --step S-15   the page on http://127.0.0.1:8765/
  .venv/bin/python -X warn_default_encoding -m evals.sitting write --step S-15   ds@v2.1, once every card is answered
                                                       and only if a value changed; --dry-run writes nothing
  .venv/bin/python -X warn_default_encoding -m evals.sitting count --run <id>    the same search on a run scored long
                                                       ago, as numbers alone; writes nothing

What they print is counts and card codes: never a model, a setup, a draft, a reading or a value; nor which answers kept
ds@v2's reading, since an answer can be changed until the scoring, whose report says it. An error nothing handled is
named by its type alone, since its text could quote a value (R-10).
"""

import argparse
import re
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path

from evals.dataset import MANIFESTS, REFERENCES, DatasetError, load_dataset, sha256_of
from evals.decision.readings import PAGE_EVENTS
from evals.ds_v2.copies import CopyError, photo_copies
from evals.ds_v2.spans import draft_spans
from evals.ds_v2.write import Composed, write
from evals.local_page import DEFAULT_PORT
from evals.records import Guard, KeyInOutput
from evals.references import DS_V2, DS_V2_1
from evals.rescore import RescoreError, recomposed, stored_executions
from evals.run import BACKEND, REPO
from evals.runner import TITLE_PAGE_ALONE
from evals.sitting import CARDS_NAME, SHOWN_AGAIN, SittingError
from evals.sitting.answers import read_cards, sha256_of_text
from evals.sitting.cards import Case
from evals.sitting.gather import first_run, gather
from evals.sitting.page import SittingApp, serve
from evals.sitting.search import search
from evals.sitting.settle import settle
from evals.stored import StoredError, record_of
from libtool.extraction.settings import ExtractionSettings
from libtool.settings import load_settings

Emit = Callable[[str], None]


def find(
    runs: Path, root: Path, step: str, extraction: ExtractionSettings, again: Sequence[str] = SHOWN_AGAIN, *, emit: Emit
) -> Path:
    """The cards' file, made or found to be the same; the folder that holds it. Refused once the run is scored."""
    folder = first_run(runs, step)
    if folder is not None and (folder / "run.json").exists():
        raise SittingError(f"{step}'s run is scored: its sitting is over")
    found = gather(runs, root, step, extraction, again)
    path = found.raw / CARDS_NAME
    if path.exists():
        if read_cards(found.raw)[0] != found.text:
            raise SittingError(f"raw/{CARDS_NAME} holds other cards than the stored runs give")
    else:
        Guard("", emit, blind=True).write(path, found.text)
    for line in counted(found.cases, found.alike):
        emit(line)
    return found.raw


def counted(cases: Sequence[Case], alike: int) -> list[str]:
    kinds = Counter[str](case.card.kind for case in cases)
    events = sum(kinds[kind] for kind in PAGE_EVENTS)
    return [
        f"cards: {len(cases)}: {kinds['field']} fields, {kinds['words']} places in the abstract pages' words, {events} "
        "notes on a whole page",
        f"places not shown because their readings look alike: {alike}",
    ]


def shown(runs: Path, root: Path, step: str, extraction: ExtractionSettings, port: int) -> None:
    """The page, until Ctrl-C."""
    raw = find(runs, root, step, extraction, emit=print)
    text, cards = read_cards(raw)
    copies = photo_copies(root / "local" / "ds-v2")
    app = SittingApp(cards, sha256_of_text(text), raw, copies, port, sys.stdout, (raw.parent / "run.json").exists)
    try:
        serve(app)
    except OSError:
        raise SittingError(f"port {port} is taken: stop the other page, or add --port with another number") from None


def corrected(
    runs: Path,
    root: Path,
    step: str,
    extraction: ExtractionSettings,
    again: Sequence[str] = SHOWN_AGAIN,
    *,
    dry: bool,
    emit: Emit,
) -> None:
    """ds@v2.1 from the answers, new files only, the manifest last, and read back through it."""
    found = settle(runs, root, step, extraction, again)
    emit(f"{found.cards} cards answered, {found.changing} of the answers change a value of {DS_V2}")
    if not found.files:
        emit(f"{DS_V2_1} is not needed; nothing written")
        return
    if dry:
        emit(f"dry run: {len(found.files)} files would be written; nothing written")
        return
    manifest = MANIFESTS[DS_V2_1]
    if (root / REFERENCES[DS_V2_1]).exists():
        raise SittingError(f"eval/{REFERENCES[DS_V2_1]}/ is already there")
    write(Composed(found.files, (), ()), root)
    items = sorted(Path(name).parts[1] for name in found.files if name != manifest)
    load_dataset(root, DS_V2_1, items)  # as the eval reads it: every file against the manifest
    emit(
        f"{len(items)} references in eval/{REFERENCES[DS_V2_1]}/ and eval/{manifest}, SHA-256 "
        f"{sha256_of(root / manifest)[:16]}…, read back through it"
    )


def count(
    runs: Path,
    root: Path,
    run_id: str,
    extraction: ExtractionSettings,
    again: Sequence[str] = SHOWN_AGAIN,
    *,
    emit: Emit,
) -> None:
    """What the search finds in a run scored before, its results already known: numbers alone, with nothing of which
    item, model or reading; as evals/decision/ reads such a run, its outputs composed by today's rules."""
    record = record_of(runs / run_id) if (runs / run_id / "run.json").is_file() else {}
    if not record or record["stopped"]:
        raise SittingError(f"{run_id}: not a finished run with a run.json, so not one that was scored before")
    dataset = load_dataset(root, DS_V2, record["items"])
    executions = [
        recomposed(execution, dataset.references[execution.item_run.item], extraction)
        for execution in stored_executions(runs / run_id, record)
        if execution.item_run.variant != TITLE_PAGE_ALONE
    ]
    spans = draft_spans(root / "local" / "ds-v2", dataset.references)
    found = search(executions, (), dataset, spans, again, 0, extraction)
    words = [case.card for case in found.cases if case.card.kind == "words"]
    either = sum(card.either for card in words)
    held = Counter(event.kind for case in found.cases for event in case.events)
    emit(f"{run_id}: {len(executions)} item-runs; no call, nothing written, and nothing here names an item or a setup")
    for line in counted(found.cases, found.alike):
        emit(line)
    pages = len({card.photos for card in words})
    emit(f"of the places in words, on {pages} pages, {either} are spans shown whatever is read")
    emit(f"page events by kind: {', '.join(f'{kind} {held[kind]}' for kind in PAGE_EVENTS)}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evals.sitting", description="The owner's blind sitting of S-15.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in {
        "find": "make the cards from the finished runs and count them",
        "serve": "serve the page on 127.0.0.1",
        "write": "write ds@v2.1 from the answers, if one changes a value",
        "count": "count the cards that a run scored before would give",
    }.items():
        sub = commands.add_parser(name, help=text)
        if name == "count":
            sub.add_argument("--run", required=True, help="the id of a run scored before")
        else:
            sub.add_argument("--step", required=True, help="the step whose blind runs are judged, S-15")
        if name == "serve":
            sub.add_argument("--port", type=int, default=DEFAULT_PORT, help="the port on 127.0.0.1 (8765)")
        if name == "write":
            sub.add_argument("--dry-run", action="store_true", help="say what would be written; write nothing")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"S-\d{2}", getattr(args, "step", "S-15")) or not re.fullmatch(
        r"[\w-]+", getattr(args, "run", "run")
    ):
        parser.error("--step is a step such as S-15, --run a run's id")
    extraction = load_settings(BACKEND / "settings.toml", None, {}).extraction  # the committed file alone (R-11)
    root = REPO / "eval"
    runs = root / "runs"
    try:
        if args.command == "find":
            find(runs, root, args.step, extraction, emit=print)
        elif args.command == "serve":
            shown(runs, root, args.step, extraction, args.port)
        elif args.command == "write":
            corrected(runs, root, args.step, extraction, dry=args.dry_run, emit=print)
        else:
            count(runs, root, args.run, extraction, emit=print)
    except (SittingError, StoredError, RescoreError, DatasetError, CopyError) as error:
        print(f"{args.command}: refused: {error}")
        return 1
    except (KeyInOutput, OSError, ValueError) as error:
        print(f"{args.command}: stopped by an error ({type(error).__name__}); nothing more was written")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
