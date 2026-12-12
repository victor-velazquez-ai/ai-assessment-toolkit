"""Presentación ejecutiva con gráficas nativas y notas vinculadas a fuentes."""
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

NAVY = "142E43"
TEAL = "14796D"
MIST = "F3F7F5"
WHITE = "FFFFFF"
INK = "213A48"
SERIES = (TEAL, "BC6B21", "9F3F4C")


def color(hex_value):
    return RGBColor.from_string(hex_value)


def text(slide, copy, x, y, w, h, size, shade=INK, bold=False):
    frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    frame.text = copy
    for paragraph in frame.paragraphs:
        paragraph.space_after = Pt(7)
        for run in paragraph.runs:
            run.font.name = "Segoe UI"
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color(shade)
    # Estimación conservadora del espacio que requiere el texto.
    characters = max(1, int(w * 72 / (size * .61)))
    estimated = sum(max(1, (len(line) + characters - 1) // characters) for line in copy.splitlines())
    if estimated * size * 1.2 + max(0, len(copy.splitlines()) - 1) * 7 > h * 72:
        raise ValueError(f"Marco insuficiente para {copy[:42]!r}")


def rect(slide, x, y, w, h, shade):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(shade)
    shape.line.fill.background()


def draw_table(slide, visual):
    headers, rows = visual["headers"], visual["rows"]
    graphic = slide.shapes.add_table(len(rows) + 1, len(headers),
                                     Inches(.83), Inches(2.68), Inches(11.65), Inches(2.7))
    table = graphic.table
    if "widths" in visual:
        for col, width in zip(table.columns, visual["widths"]):
            col.width = Inches(width)
    for i, row in enumerate([headers, *rows]):
        for j, content in enumerate(row):
            cell = table.cell(i, j)
            cell.margin_left, cell.margin_right = Inches(.13), Inches(.07)
            cell.margin_top = cell.margin_bottom = Inches(.06)
            cell.fill.solid()
            cell.fill.fore_color.rgb = color(NAVY if i == 0 else WHITE if i % 2 else "E8F2ED")
            cell.text = str(content)
            cell.text_frame.word_wrap = True
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Segoe UI"
                    run.font.size = Pt(16)
                    run.font.bold = i == 0
                    run.font.color.rgb = color(WHITE if i == 0 else INK)


def draw_chart(slide, visual):
    data = CategoryChartData()
    data.categories = visual["categories"]
    for name, values in visual["series"]:
        data.add_series(name, values)
    is_line = visual["kind"] == "line"
    kind = XL_CHART_TYPE.LINE if is_line else XL_CHART_TYPE.BAR_CLUSTERED
    chart = slide.shapes.add_chart(kind, Inches(.83), Inches(2.4), Inches(11.65), Inches(3.58), data).chart
    chart.font.name = "Segoe UI"
    chart.font.size = Pt(13)
    chart.has_legend = is_line
    if is_line:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
    chart.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    chart.value_axis.tick_labels.number_format = '"$"0,"k";"-"$0,"k"'
    chart.value_axis.has_major_gridlines = True
    chart.value_axis.major_gridlines.format.line.color.rgb = color("D9E2E3")
    for i, series in enumerate(chart.series):
        if is_line:
            series.format.line.color.rgb = color(SERIES[i])
            series.format.line.width = Pt(2.6)
        else:
            series.format.fill.solid()
            series.format.fill.fore_color.rgb = color(TEAL)
            series.invert_if_negative = False


def decision_cards(slide, cards):
    for i, (label, amount, note) in enumerate(cards):
        x = .83 + i * 3.9
        rect(slide, x, 2.85, 3.65, 1.99, WHITE)
        text(slide, label.upper(), x + .2, 3.07, 3.22, .35, 11, TEAL, True)
        text(slide, amount, x + .2, 3.49, 3.26, .74, 27, NAVY, True)
        text(slide, note, x + .2, 4.29, 3.22, .4, 11, INK)


def build(path, doc):
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    deck.core_properties.author = deck.core_properties.last_modified_by = "Briarwell Equipment Services"
    deck.core_properties.title = "Decision briefing | " + doc["version"]
    for i, card in enumerate(doc["slides"], 1):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        background = slide.background.fill
        background.solid()
        background.fore_color.rgb = color(NAVY if i == 1 else MIST)
        visual = card.get("visual", {})
        if i == 1:
            rect(slide, .82, 1.25, .12, 3.9, "41B4A1")
            text(slide, "BRIARWELL EQUIPMENT SERVICES", 1.16, 1.24, 11.3, .4, 13, "A0DFD2", True)
            text(slide, card["title"], 1.13, 2.03, 10.9, 2.0, 48, WHITE, True)
            text(slide, card["body"], 1.18, 4.25, 10.8, 1.18, 22, WHITE)
        else:
            rect(slide, 0, 0, 13.333, .15, TEAL)
            text(slide, card["section"], .82, .63, 11.3, .36, 13, TEAL, True)
            text(slide, card["title"], .8, 1.18, 11.8, 1.15, 34, NAVY, True)
            if visual.get("kind") == "cards":
                decision_cards(slide, visual["items"])
                text(slide, card["body"], .85, 5.35, 11.5, .76, 18)
            elif visual.get("kind") == "table":
                draw_table(slide, visual)
                text(slide, card["body"], .85, 5.81, 11.5, .76, 16)
            elif visual.get("kind") in {"line", "bar"}:
                draw_chart(slide, visual)
                text(slide, card["body"], .85, 6.09, 11.5, .49, 15)
            else:
                rect(slide, .82, 2.7, 11.66, 2.7, WHITE)
                text(slide, card["body"], 1.16, 3.06, 10.9, 1.98, 21)
        text(slide, f"{doc['date']}    |    {doc['version']}", .83, 6.88, 11.3, .31, 11,
             "B9D6D4" if i == 1 else TEAL)
        slide.notes_slide.notes_text_frame.text = card["notes"]
    deck.save(path)
