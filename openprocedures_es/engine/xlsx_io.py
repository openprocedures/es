"""Lectura y escritura mínima de XLSX sin dependencias externas."""

from __future__ import annotations

import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class XlsxIo:
    """Importa y exporta hojas simples de libros registro."""

    @staticmethod
    def write(path: Path, headers: list[str], rows: list[list[str]]) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        sheet_rows = [headers] + rows
        cells = []
        for r_idx, row in enumerate(sheet_rows, start=1):
            cell_xml = []
            for c_idx, value in enumerate(row, start=1):
                col = XlsxIo._col(c_idx)
                cell_xml.append(
                    f'<c r="{col}{r_idx}" t="inlineStr"><is><t>{escape(str(value))}</t></is></c>'
                )
            cells.append(f'<row r="{r_idx}">{"".join(cell_xml)}</row>')
        sheet = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f'<sheetData>{"".join(cells)}</sheetData></worksheet>'
        )
        workbook = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="libro" sheetId="1" r:id="rId1"/></sheets></workbook>'
        )
        rels = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/>'
            "</Relationships>"
        )
        workbook_rels = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            'Target="worksheets/sheet1.xml"/>'
            "</Relationships>"
        )
        content_types = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            "</Types>"
        )
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml", content_types)
            archive.writestr("_rels/.rels", rels)
            archive.writestr("xl/workbook.xml", workbook)
            archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
            archive.writestr("xl/worksheets/sheet1.xml", sheet)
        return path

    @staticmethod
    def read(path: Path) -> list[dict[str, str]]:
        with zipfile.ZipFile(path) as archive:
            shared: list[str] = []
            if "xl/sharedStrings.xml" in archive.namelist():
                root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
                for item in root.findall("m:si", NS):
                    texts = [node.text or "" for node in item.findall(".//m:t", NS)]
                    shared.append("".join(texts))
            sheet_name = "xl/worksheets/sheet1.xml"
            root = ET.fromstring(archive.read(sheet_name))
        rows: list[list[str]] = []
        for row in root.findall("m:sheetData/m:row", NS):
            values: list[str] = []
            for cell in row.findall("m:c", NS):
                cell_type = cell.get("t")
                if cell_type == "inlineStr":
                    text = "".join(node.text or "" for node in cell.findall(".//m:t", NS))
                    values.append(text)
                elif cell_type == "s":
                    node = cell.find("m:v", NS)
                    idx = int(node.text if node is not None and node.text else "0")
                    values.append(shared[idx] if idx < len(shared) else "")
                else:
                    node = cell.find("m:v", NS)
                    values.append(node.text if node is not None and node.text else "")
            rows.append(values)
        if not rows:
            return []
        headers = [item.strip() for item in rows[0]]
        records = []
        for raw in rows[1:]:
            record = {}
            for idx, header in enumerate(headers):
                record[header] = raw[idx] if idx < len(raw) else ""
            records.append(record)
        return records

    @staticmethod
    def _col(index: int) -> str:
        label = ""
        while index:
            index, rem = divmod(index - 1, 26)
            label = chr(65 + rem) + label
        return label
