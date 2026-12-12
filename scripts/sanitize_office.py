"""Retira autoría del host en copias recalculadas sin modificar sus celdas."""
from pathlib import Path
import re
from uuid import uuid4
from zipfile import ZipFile

from assessment_toolkit.io import ART

IDENTITY = "Briarwell Equipment Services"
PATTERN = re.compile(rb"(<(?:[a-z]+:)?(?:lastModifiedBy|creator)(?:\s[^<>]*)?>)[^<]*(</(?:[a-z]+:)?(?:lastModifiedBy|creator)>)")


ABSOLUTE_PATH = re.compile(rb"<[A-Za-z0-9]+:absPath\b[^<>]*/>")


def sanitize(path):
    temp = path.with_name(f".{path.name}-{uuid4().hex}.tmp")
    try:
        with ZipFile(path) as origin, ZipFile(temp, "w") as destination:
            for info in origin.infolist():
                data = origin.read(info.filename)
                if info.filename == "docProps/core.xml":
                    data = PATTERN.sub(rb"\g<1>" + IDENTITY.encode() + rb"\g<2>", data)
                if info.filename == "xl/workbook.xml":
                    data = ABSOLUTE_PATH.sub(b"", data)
                destination.writestr(info, data)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    for export in sorted(ART.glob("D*/*-recalculated.xlsx")):
        sanitize(export)
    print("Copias de Office sin metadatos de autoría del host.")
