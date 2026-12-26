"""
evals/sitting/gather.py — a step's finished blind runs, ds@v2 and the cards they give, for the commands that find, show
and end the sitting. It reads the sealed outputs in memory and prints nothing. Nothing is gathered while a run is still
owed (definitions 4 and 5 of the S-15 spec), since its runs could bring other cards.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from evals.dataset import MANIFESTS, Dataset, load_dataset, sha256_of
from evals.decision.parts import feeds
from evals.ds_v2.spans import draft_spans
from evals.followups import owed, stored
from evals.references import DS_V2
from evals.runner import Execution
from evals.sitting import SittingError
from evals.sitting.answers import cards_text
from evals.sitting.cards import Case
from evals.sitting.search import search
from evals.stored import record_of
from libtool.extraction.settings import ExtractionSettings


@dataclass(frozen=True)
class Gathered:
    """`raw` is the folder that keeps the sitting's files, `feeding` the runs that feed the measures, `text` what
    cards.json holds of the cards."""

    raw: Path
    dataset: Dataset
    feeding: tuple[Execution, ...]
    cases: tuple[Case, ...]
    alike: int
    text: str


def first_run(runs: Path, step: str) -> Path | None:
    """The step's first finished run, by the runs' records alone: no stored output is opened."""
    for folder in sorted(path for path in runs.glob("*") if path.is_dir()):
        record = record_of(folder)
        if record.get("step") == step and "plan_id" in record and record["stopped"] is None:
            return folder
    return None


def gather(runs: Path, root: Path, step: str, extraction: ExtractionSettings, again: Sequence[str]) -> Gathered:
    """`again` are the spans shown whatever is read; raises SittingError, or StoredError as evals/followups.py does."""
    found = stored(runs, step)
    if owed(found.parts) is not None:
        raise SittingError(f"{step} has runs still to be made before the sitting: --plan follow-up")
    seed = record_of(runs / found.run_ids[0])["seed"]
    dataset = load_dataset(root, DS_V2, found.items)
    spans = draft_spans(root / "local" / "ds-v2", dataset.references)
    replaced = found.parts.replaced
    searched = search(found.executions, replaced, dataset, spans, again, seed, extraction)
    facts = {
        "step": step,
        "dataset": DS_V2,
        "manifest_sha256": sha256_of(root / MANIFESTS[DS_V2]),
        "seed": seed,
        "runs": list(found.run_ids),
    }
    return Gathered(
        raw=runs / found.run_ids[0] / "raw",
        dataset=dataset,
        feeding=tuple(run for run in found.executions if feeds(run, run.item_run.setup.name in replaced)),
        cases=searched.cases,
        alike=searched.alike,
        text=cards_text(facts, [case.card for case in searched.cases]),
    )
