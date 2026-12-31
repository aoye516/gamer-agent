"""Prepare the optional Chinese edition from a local Noto Serif SC variable TTF."""

import io
import json
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as PdfFont

HERE = Path(__file__).resolve().parent


def register(path):
    labels = json.loads((HERE / "labels.zh-CN.json").read_text())
    text = (HERE / "manuscript.zh-CN.md").read_text() + "".join(labels.values())
    base = TTFont(path, recalcTimestamp=False)
    missing = {c for c in text if not c.isspace() and ord(c) not in base.getBestCmap()}
    if missing:
        raise ValueError(f"Missing glyphs: {missing}")
    keep = subset.Subsetter()
    keep.populate(text=text, unicodes=range(32, 127))
    keep.subset(base)
    for name, weight in [("Han", 400), ("HanB", 700)]:
        buffer = io.BytesIO()
        face = instantiateVariableFont(base, {"wght": weight})
        # Keep ReportLab's two embedded subsets distinct.
        face["name"].setName("GamerAgentReportSC-" + str(weight), 6, 3, 1, 1033)
        face.save(buffer)
        buffer.seek(0)
        pdfmetrics.registerFont(PdfFont(name, buffer))
    pdfmetrics.registerFontFamily("Han", normal="Han", bold="HanB")
    return labels
