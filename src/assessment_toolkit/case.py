"""Manifiesto de congelación del caso y de sus reglas de medición."""
from .io import CASE, ROOT, file_map, now, read_json, sha, write_json, write_text
import json

SOURCES = (
    "queries/discover.sql", "queries/portal.sql", "queries/reconcile_rollup.sql", "src/assessment_toolkit/demos/d2.py",
    "src/assessment_toolkit/warranty.py", "src/assessment_toolkit/poc.py",
)


def frozen_files():
    inputs = {f"cases/briarwell/{path}": digest for path, digest in file_map(
        CASE, ("freeze.json", "FROZEN.md", "review/d1-lead-review.json")
    ).items()}
    from .io import file_hash
    inputs.update({path: file_hash(ROOT / path) for path in SOURCES})
    return inputs


def freeze():
    old = read_json(CASE / "freeze.json")
    files = frozen_files()
    transcript = "transcripts/02-02.txt"
    if old["files"].get(transcript) != files[f"cases/briarwell/{transcript}"]:
        raise ValueError("La transcripción D1 cambió después de su congelación")
    utc = now()
    digest = sha(json.dumps(files, sort_keys=True).encode())
    write_json(CASE / "freeze.json", {
        "utc": utc, "transcript_frozen_utc": old.get("transcript_frozen_utc", old["utc"]),
        "sha256": digest, "files": {transcript: old["files"][transcript]},
        "measurement_sources": files,
        "predecessor": {"utc": old["utc"], "sha256": old["sha256"]} if old.get("sha256") else None,
    })
    write_text(CASE / "FROZEN.md",
               f"# Frozen measurement inputs\n\nUTC {utc}\n\nSHA-256 `{digest}`\n\n"
               f"Transcript 2.2 UTC {old.get('transcript_frozen_utc', old['utc'])}\n\n"
               "See freeze.json for the hash of each source, including the sample, reference, "
               "thresholds, scoring weights and scenarios.\n\n"
               "Version 2 freezes branch attribution and rollup exclusions before their first count. "
               "The frozen 2.2 transcript and its request are unchanged. See predecessor in freeze.json.\n")


def verify_frozen():
    frozen = read_json(CASE / "freeze.json")
    if frozen.get("measurement_sources") != frozen_files():
        raise ValueError("La congelación del caso o del contrato de medición no coincide")
    return frozen
