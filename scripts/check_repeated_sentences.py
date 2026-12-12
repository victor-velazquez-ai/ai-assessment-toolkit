"""Comprueba frases repetidas entre voces y sesiones del caso."""
from collections import Counter
import re

from assessment_toolkit.io import CASE


def main():
    sentences = Counter()
    for path in sorted((CASE / "transcripts").glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        if "Classification: transcripción ficticia" not in text:
            raise ValueError(f"Falta el rótulo de ficción en {path.name}")
        for line in text.splitlines():
            spoken = re.match(r"^\[\d\d:\d\d:\d\d\] [^:]+: (.*)$", line)
            if spoken:
                for sentence in re.split(r"(?<=[.!?])\s+", spoken[1]):
                    canonical = " ".join(re.findall(r"[a-z0-9]+", sentence.lower()))
                    if len(canonical.split()) >= 8:
                        sentences[canonical] += 1
    repeated = [(sentence, hits) for sentence, hits in sentences.items() if hits > 1]
    if repeated:
        raise ValueError(f"Frases largas repetidas: {repeated}")
    print(f"Realismo · {len(sentences)} oraciones largas sin repetición.")


if __name__ == "__main__":
    main()
