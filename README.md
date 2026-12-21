# Build queue

**Does the best ranking make the best alert queue?** At three units per miss, events-only TabPFN-Rel wins with loss 861 versus 887 for nested and 866 for the handcrafted baseline. At 310 alerts only the nested model fits.

**[▶ Watch and try the interactive replay](https://himanshu748.github.io/tabpfn-workshop/triage/)** · [Download MP4](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/triage/walkthrough.mp4) · [Actual terminal output](transcript.txt) · [Code](run.py)

## [When does the ranking winner lose the queue?](study.md)

At 400 available alerts, the preferred queue moves from nested to events to the hand-built baseline as the penalty for a miss increases.

[Reproduce the comparison](https://github.com/himanshu748/tabpfn-workshop/blob/main/STUDIES.md)

![Results](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/triage/result.png)

## How it works

Enumerate integer confusion matrices compatible with four-decimal accuracy and F1, then minimize worst-case false positives plus --miss times misses under --capacity. Assumes the published threshold and 551 pushes among 2,223 repos. This is a retrospective workload estimate. It cannot recover the identity of individual repositories.

## Run locally

From this directory with Python 3.12, run the following commands.


```bash
python run.py
python run.py --capacity 310
```

## Evidence and reproduction

This project uses **existing model runs** from [tabpfn-rel-nested-gharchive](https://github.com/himanshu748/tabpfn-rel-nested-gharchive). The new contribution is the analysis or decision logic above. No fresh inference is implied. The linked repository contains the model pipeline and data preparation steps. Fresh hosted runs consume allowance. The default demo uses only the Python standard library.

GH Archive for 2 January 2024 links repositories, actors, events and child records by ID. The question is whether a repository active in the preceding 30 minutes receives a push in the next 30. At 05:00 UTC the 2,223 active repositories have a 24.79% positive rate. Run the upstream download, prepare, ablation and evaluation scripts for the full model. Published nested TabPFN-Rel achieved 0.7873 AP against 0.7766 for events only and 0.7516 for hand-built LightGBM. All comparisons come from a single anchor. The scripts embed the rounded scores used for the decision.

[Apache 2.0](LICENSE) covers the project code. Upstream data and models keep their own terms.

## Verify against the source experiment

This replaces the nested score with the TabPFN-Rel evaluation file. Comparison scores stay fixed. Only compare runs using the same task and cutoff.

From this project directory, check out the exact upstream revision and use its outputs directly. For new model calls, follow the [upstream instructions](https://github.com/himanshu748/tabpfn-rel-nested-gharchive/tree/d8ef486566dd225974281c6470382139cd3b135c).

```bash
SRC=$(mktemp -d)
git clone https://github.com/himanshu748/tabpfn-rel-nested-gharchive.git "$SRC"
git -C "$SRC" checkout --detach d8ef486566dd225974281c6470382139cd3b135c
python run.py --nested "$SRC/results/tabpfn_rel_nested.json"
```

## Offline check

Run `python check.py` from the repository root with Python 3.12. This checks the decision logic with bundled inputs without making model calls.

The [interactive demo](https://himanshu748.github.io/tabpfn-workshop/triage/) is hosted in the shared gallery. This repository contains the standalone project extracted from [the original folder](https://github.com/himanshu748/tabpfn-workshop/tree/main/triage).

## Direct TabPFN-Rel experiment

Rank repositories by predicted push probability and take the highest 380. Report hits, missed pushes, unused work on negatives and demand at a 0.5 cutoff. Ties follow the sorted entity keys. Change the limit with --capacity.

`python live_rel.py` runs a synthetic logic check with NumPy. For hosted execution use the pinned checkout above and the upstream authentication instructions. From this project run the following only if you want to send public GH Archive data and spend Prior Labs credits.

```bash
DRIVER="$PWD/live_rel.py"
(cd "$SRC" && uv sync && bash scripts/download_data.sh && \
 uv run python scripts/prepare_gharchive.py && uv run python scripts/make_ablation.py && \
 uv run python "$DRIVER" --allow-hosted-nested)
```

The bundled metrics are from the earlier benchmark. The new per-entity analysis requires a fresh fit and has only been exercised on synthetic predictions here.
