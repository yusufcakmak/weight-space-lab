"""Recount the protected-write layer test from scalar summaries, using Python 3.10+."""
from hashlib import sha256
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = "68b58ec32b48df2513a27a57d9715821beae0023af7403246dcc72612b80b824"
ARMS = ("unchanged", "joint", "uniform", "project", "prior", "candidate")
LIMITS = dict(target_error=.10, worst_identity=.20, fit_residual=.05,
              probe_residual=.50, size=1.25)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ratio(num, den):
    require(den > 0 and num >= 0 and math.isfinite(num + den), "Invalid squared norms")
    return math.sqrt(num / den)


def vector(values, n):
    require(len(values) == n and all(type(x) in (int, float) and math.isfinite(x)
            and x >= 0 for x in values), "Incomplete or invalid evidence")
    return values


def recount(model):
    arms = model["arms"]
    require(set(arms) == set(ARMS), "Missing or extra comparison")
    ref = arms["joint"]
    targets = vector(model["reserved_reference_sq"], 12)
    probes = vector(ref["probe_sq"], 108)
    rows = {}
    for name in ARMS:
        arm = arms[name]
        err = vector(arm["reserved_error_sq"], 12)
        shifts = vector(arm["probe_sq"], 108)
        rows[name] = dict(
            fit_error=ratio(arm["fit_error_sq"], model["fit_reference_sq"]),
            target_error=ratio(math.fsum(err), math.fsum(targets)),
            worst_identity=max(ratio(a, b) for a, b in zip(err, targets)),
            fit_residual=ratio(arm["guard_sq"], ref["guard_sq"]),
            probe_residual=ratio(math.fsum(shifts), math.fsum(probes)),
            size=ratio(arm["update_sq"], ref["update_sq"]),
            probes_worse=sum(a > b for a, b in zip(shifts, probes)))
    require(rows["joint"]["target_error"] == rows["joint"]["fit_error"] == 0,
            "Reference drift")
    require(rows["unchanged"]["target_error"] == rows["unchanged"]["fit_error"] == 1
            and rows["unchanged"]["probe_residual"] == rows["unchanged"]["fit_residual"]
            == rows["unchanged"]["size"] == 0, "No-op drift")
    c = rows["candidate"]
    failed = [name for name, limit in LIMITS.items() if c[name] > limit]
    if c["probe_residual"] >= rows["uniform"]["probe_residual"]:
        failed.append("uniform_control")
    if model["restored"] is not True:
        failed.append("rollback")
    return rows, failed


def main():
    data = (HERE / "evidence.json").read_bytes()
    require(sha256(data).hexdigest() == DIGEST, "Evidence digest changed")
    models = json.loads(data)["models"]
    require(set(models) == {"Qwen3.5-4B", "SmolLM2-360M"}, "Unexpected model set")
    for name, model in models.items():
        rows, failed = recount(model)
        print(name, "  fit      reserved  worst     guards   probes   size    worse/108")
        for label, row in rows.items():
            print(f"{label:15}", *(f"{row[k]:8.2%}" for k in ("fit_error", *LIMITS)),
                  row["probes_worse"])
        require(set(failed) == {"target_error", "worst_identity", "probe_residual",
                               "uniform_control"}, "Decision drift")
        print("Rejected on " + ", ".join(failed))
    print("Recount verified. No generated answers or deployment claim.")


if __name__ == "__main__":
    main()
