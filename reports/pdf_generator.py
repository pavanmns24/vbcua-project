from __future__ import annotations

from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors


def build_pdf_report(payload: dict) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4, title="VBCUA Report")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Voice-Based Concept Understanding Analyser Report", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"User: {payload.get('user_name', 'Demo User')}", styles["Normal"]))
    story.append(Paragraph(f"Topic: {payload.get('topic', 'Custom Concept')}", styles["Normal"]))
    story.append(Paragraph(f"Final Score: {payload.get('score', 0):.1f}/100", styles["Heading2"]))
    story.append(Paragraph(f"Understanding Label: {payload.get('label', 'N/A')}", styles["Heading2"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Feedback", styles["Heading2"]))
    story.append(Paragraph(str(payload.get("feedback", "")), styles["Normal"]))
    story.append(Paragraph(str(payload.get("semantic_feedback", "")), styles["Normal"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Transcript", styles["Heading2"]))
    story.append(Paragraph(str(payload.get("transcript", ""))[:3000], styles["BodyText"]))
    story.append(Spacer(1, 12))

    metrics = payload.get("audio_features", {})
    table_data = [["Metric", "Value"]] + [[key.replace("_", " ").title(), str(value)] for key, value in metrics.items()]
    table_data.append(["Semantic Similarity", f"{payload.get('semantic_similarity', 0):.3f}"])
    table = Table(table_data, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(Paragraph("Metrics", styles["Heading2"]))
    story.append(table)

    document.build(story)
    return buffer.getvalue()
