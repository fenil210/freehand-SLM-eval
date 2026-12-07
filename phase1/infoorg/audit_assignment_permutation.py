"""Post-hoc fixed-coverage, fixed-tree random assignment diagnostic."""
import argparse
import json
import random
from statistics import mean

from audit_inbox_credit import P, is_unplaced, mapping, structure_metrics


def fixed_slot_null(out, gold, *, seed, repeats):
    ids = [i for i in sorted(out) if not is_unplaced(out[i])]
    slots = [out[i] for i in ids]
    actual = structure_metrics(out, gold)["structure_score"]
    rng = random.Random(seed)
    draws = []
    if len(set(slots)) <= 1:
        draws = [actual] * repeats
    else:
        for _ in range(repeats):
            shuffled = rng.sample(slots, len(slots))
            trial = {**out, **dict(zip(ids, shuffled, strict=True))}
            draws.append(structure_metrics(trial, gold)["structure_score"])
    return {
        "placed": len(ids), "seed": seed, "distinct_slots": len(set(slots)),
        "actual": actual, "null_mean": mean(draws),
        "actual_minus_null_mean": actual - mean(draws),
        "null_ge_actual": sum(x >= actual - 1e-12 for x in draws),
        "null_scores": draws,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=199)
    args = parser.parse_args()
    if args.repeats < 1:
        raise ValueError("At least one permutation is required")
    out = []
    for i, receipt in enumerate(sorted((P / "comparative-runs").glob("*/react/receipt.json"))):
        r = json.loads(receipt.read_text())
        if not r["metric"]["valid_output"]:
            continue
        task = r["metric"]["task"]
        assignment = mapping(receipt.with_name("output.json"), "assignments")
        reference = mapping(P / "up" / "benchmark" / "inputs" / "reference" /
                            f"{task}.json", "records")
        record = fixed_slot_null(assignment, reference, seed=48201+i, repeats=args.repeats)
        if abs(record["actual"] - r["metric"]["structure_score"]) > 1e-12:
            raise ValueError(f"Replay score differs for {task}")
        if record["placed"] != len(assignment) - r["metric"]["unplaced"]:
            raise ValueError(f"Replay coverage differs for {task}")
        out.append({"task": task, **record})
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
