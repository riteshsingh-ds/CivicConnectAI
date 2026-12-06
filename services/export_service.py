"""
CivicConnect AI
Export Service

Exports civic issue records into CSV, Excel, and PDF formats,
including individual citizen complaint receipts.
"""

from io import BytesIO
from datetime import datetime, timezone
from xml.sax.saxutils import escape

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


EXPORT_COLUMNS = [
    "tracking_id",
    "title",
    "category",
    "priority",
    "status",
    "location",
    "assigned_department",
    "ai_summary",
    "created_at",
    "resolved_at",
]

COLUMN_LABELS = {
    "tracking_id": "Tracking ID",
    "title": "Issue Title",
    "category": "Category",
    "priority": "Priority",
    "status": "Status",
    "location": "Location",
    "assigned_department": "Department",
    "ai_summary": "AI Summary",
    "created_at": "Reported At",
    "resolved_at": "Resolved At",
}


def _format_ts(value):
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M UTC")
    return str(value)


def _prepare_records(issues):
    """Convert issue dictionaries into clean export records."""
    records = []
    for issue in issues or []:
        if not isinstance(issue, dict):
            continue
        record = {}
        for column in EXPORT_COLUMNS:
            value = issue.get(column)
            if value is None:
                value = ""
            elif isinstance(value, datetime):
                value = value.strftime("%Y-%m-%d %H:%M")
            else:
                value = str(value)
            record[COLUMN_LABELS[column]] = value
        records.append(record)
    return records


def export_issues_csv(issues):
    """Return issue records as UTF-8 CSV bytes."""
    records = _prepare_records(issues)
    dataframe = pd.DataFrame(records, columns=list(COLUMN_LABELS.values()))
    return dataframe.to_csv(index=False).encode("utf-8-sig")


def export_issues_excel(issues):
    """Return a formatted Excel workbook as bytes."""
    records = _prepare_records(issues)
    dataframe = pd.DataFrame(records, columns=list(COLUMN_LABELS.values()))

    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(writer, sheet_name="Civic Issues", index=False)
        worksheet = writer.sheets["Civic Issues"]
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        from openpyxl.styles import Font, PatternFill
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(fill_type="solid", fgColor="173B67")
        for cell in worksheet[1]:
            cell.font = header_font
            cell.fill = header_fill

        for column_cells in worksheet.columns:
            column_letter = column_cells[0].column_letter
            max_length = max(len(str(cell.value or "")) for cell in column_cells)
            worksheet.column_dimensions[column_letter].width = min(
                max(max_length + 3, 14),
                45,
            )

    output.seek(0)
    return output.getvalue()


def export_issues_pdf(issues):
    """Return a landscape PDF report of all filtered issues as bytes."""
    records = _prepare_records(issues)
    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=10 * mm,
        leftMargin=10 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=17,
        leading=21,
        textColor=colors.HexColor("#173B67"),
        spaceAfter=6,
    )
    small_style = ParagraphStyle(
        "SmallText",
        parent=styles["BodyText"],
        fontSize=6.5,
        leading=8,
        wordWrap="CJK",
    )
    heading_style = ParagraphStyle(
        "TableHeading",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9,
        textColor=colors.white,
        alignment=TA_CENTER,
    )

    story = [
        Paragraph("CivicConnect AI — Civic Issues Report", title_style),
        Paragraph(
            "Generated: " + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            styles["Normal"],
        ),
        Spacer(1, 8),
    ]

    headers = [Paragraph(escape(label), heading_style) for label in COLUMN_LABELS.values()]
    table_data = [headers]

    if records:
        for record in records:
            row = [
                Paragraph(escape(str(record.get(label, ""))), small_style)
                for label in COLUMN_LABELS.values()
            ]
            table_data.append(row)
    else:
        table_data.append(
            [Paragraph("No issue records available.", small_style)]
            + [""] * (len(headers) - 1)
        )

    available_width = landscape(A4)[0] - 20 * mm
    proportions = [1.0, 1.4, 1.0, 0.7, 0.8, 1.2, 1.0, 1.7, 1.0, 1.0]
    total = sum(proportions)
    column_widths = [available_width * (value / total) for value in proportions]

    table = Table(table_data, colWidths=column_widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173B67")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
    ]))

    story.append(table)
    document.build(story)
    output.seek(0)
    return output.getvalue()


def export_single_issue_pdf(issue: dict) -> bytes:
    """Return a clean PDF receipt/report for a single civic complaint."""
    if not isinstance(issue, dict):
        raise ValueError("Invalid issue record.")

    output = BytesIO()
    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SingleTitle",
        parent=styles["Title"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#173B67"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "SingleSub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=10,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
    )

    tracking_id = str(issue.get("tracking_id") or "Unavailable")
    story = [
        Paragraph("CivicConnect AI — Complaint Report", title_style),
        Paragraph(
            f"MLH Hackdays 3.0 · Smart Civic Intelligence & Issue Resolution Platform · Tracking ID: {escape(tracking_id)}",
            subtitle_style,
        ),
    ]

    details = [
        ["Tracking ID", tracking_id],
        ["Title", str(issue.get("title") or "Untitled")],
        ["Category", str(issue.get("category") or "Other")],
        ["Priority", str(issue.get("priority") or "Medium")],
        ["Status", str(issue.get("status") or "Submitted")],
        ["Location", str(issue.get("location") or "Not provided")],
        ["Assigned Department", str(issue.get("assigned_department") or "Pending assignment")],
        ["Reported At", _format_ts(issue.get("created_at")) or "—"],
        ["Resolved At", _format_ts(issue.get("resolved_at")) or "Not yet resolved"],
    ]

    table_rows = [
        [Paragraph(f"<b>{escape(k)}</b>", body_style), Paragraph(escape(v), body_style)]
        for k, v in details
    ]
    info_table = Table(table_rows, colWidths=[50 * mm, 124 * mm], hAlign="LEFT")
    info_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F1F5F9")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(info_table)

    story.append(Paragraph("Citizen Description", section_style))
    story.append(Paragraph(escape(str(issue.get("description") or "No description.")), body_style))

    if issue.get("ai_summary"):
        story.append(Paragraph("Gemini AI Summary", section_style))
        story.append(Paragraph(escape(str(issue.get("ai_summary"))), body_style))

    if issue.get("admin_note"):
        story.append(Paragraph("Administrator Response", section_style))
        story.append(Paragraph(escape(str(issue.get("admin_note"))), body_style))

    story.append(Spacer(1, 14))
    story.append(
        Paragraph(
            f"Generated on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} by CivicConnect AI.",
            subtitle_style,
        )
    )

    document.build(story)
    output.seek(0)
    return output.getvalue()
