"""Libros editables con encabezados, fórmulas y formatos comunes."""
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

USD = '"$"#,##0.00;[Red]("$"#,##0.00)'
RATE = "0.00%"
MEASURE = "0.000000"


def workbook():
    book = Workbook()
    book.properties.creator = book.properties.lastModifiedBy = "Briarwell Equipment Services"
    book.remove(book.active)
    return book


def table(book, name, headers, rows, formats=None):
    page = book.create_sheet(name)
    page.append(headers)
    for row in rows:
        page.append(list(row))
    page.freeze_panes = "B2"
    page.auto_filter.ref = page.dimensions
    for col, cells in enumerate(page.columns, 1):
        width = min(54, max(13, max(len(str(cell.value or "")) for cell in cells if cell.data_type != "f") + 2))
        page.column_dimensions[get_column_letter(col)].width = width
        for cell in cells:
            if cell.row == 1:
                cell.fill = PatternFill("solid", fgColor="142E43")
                cell.font = Font(color="FFFFFF", bold=True)
                cell.alignment = Alignment(wrap_text=True, vertical="center")
            elif col in (formats or {}):
                cell.number_format = formats[col]
    page.row_dimensions[1].height = 29
    return page


def records(book, name, rows):
    return table(book, name, list(rows[0]), (row.values() for row in rows))


def source(sheet, cell, description):
    sheet[cell].comment = Comment(description, "Briarwell Equipment Services")


def save(book, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)
