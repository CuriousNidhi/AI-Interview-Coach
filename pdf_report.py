import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import datetime
logger = logging.getLogger(__name__)


def _build_document_from_dict(data_dict: Dict[str, Any]) -> bytes:
    """Internal helper retained for backward compatibility."""
    # This function is intentionally simple; see `generate_pdf_report` below.
    return generate_pdf_report(data_dict)


def generate_pdf_report(data_dict: Dict[str, Any], filename: str = "report.pdf") -> bytes:
    """Generate a professional interview report as PDF bytes.

    Args:
        data_dict: Structured analysis and feedback data.
        filename: Logical filename (used for metadata only).

    Returns:
        PDF document bytes suitable for sending to a browser or download button.
    """
    try:
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=20 * mm,
            rightMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            title="AI Smart Interview Coach Report",
            author="AI Smart Interview Coach",
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "Title",
            parent=styles["Title"],
            fontSize=22,
            leading=26,
            alignment=1,
            spaceAfter=12,
        )
        header_style = ParagraphStyle(
            "Header",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            spaceBefore=12,
            spaceAfter=6,
        )
        normal_style = ParagraphStyle(
            "Normal",
            parent=styles["BodyText"],
            fontSize=10,
            leading=14,
            spaceAfter=4,
        )
        emphasized_style = ParagraphStyle(
            "Emphasized",
            parent=styles["BodyText"],
            fontSize=10,
            leading=14,
            backColor=colors.whitesmoke,
            spaceBefore=4,
            spaceAfter=4,
            leftIndent=4,
            rightIndent=4,
        )

        story = []

        candidate_name = data_dict.get("candidate_name", "") or "Candidate"
        date_str = data_dict.get("date", "") or ""
        confidence_score = data_dict.get("confidence_score", 0)
        level = data_dict.get("level", "")
        emotion = data_dict.get("emotion", "")
        eye_contact_score = data_dict.get("eye_contact_score", 0)
        filler_count = data_dict.get("filler_count", 0)
        clarity_score = data_dict.get("clarity_score", 0)
        speech_emotion_score = data_dict.get("speech_emotion_score", 0)
        transcript = data_dict.get("transcript", "") or "(No transcript available)"
        llm_feedback = data_dict.get("llm_feedback") or {}

        behavioral_analysis = llm_feedback.get("behavioral_analysis", "")
        communication_feedback = llm_feedback.get("communication_feedback", "")
        confidence_feedback = llm_feedback.get("confidence_feedback", "")
        tone_analysis = llm_feedback.get("tone_analysis", "")
        star_suggestion = llm_feedback.get("star_suggestion", "")
        improved_answer = llm_feedback.get("improved_answer", "")

        # Cover / summary block
        story.append(Paragraph("AI Smart Interview Coach Report", title_style))

        summary_lines = []
        summary_lines.append(f"<b>Candidate:</b> {candidate_name}")
        if date_str:
            summary_lines.append(f"<b>Date:</b> {date_str}")
        summary_lines.append(f"<b>Overall Confidence Score:</b> {confidence_score}")
        if level:
            summary_lines.append(f"<b>Performance Level:</b> {level}")
        if tone_analysis:
            summary_lines.append(f"<b>Detected Tone:</b> {tone_analysis}")

        story.append(Paragraph("<br/>".join(summary_lines), normal_style))
        story.append(Spacer(1, 8))

        # Performance breakdown table
        story.append(Paragraph("Section 1: Performance Breakdown", header_style))

        table_data = [
            [Paragraph("<b>Metric</b>", normal_style), Paragraph("<b>Value</b>", normal_style)],
            [Paragraph("Facial Emotion", normal_style), Paragraph(str(emotion), normal_style)],
            [Paragraph("Eye Contact Score", normal_style), Paragraph(f"{eye_contact_score}", normal_style)],
            [Paragraph("Filler Count", normal_style), Paragraph(f"{filler_count}", normal_style)],
            [Paragraph("Speech Clarity Score", normal_style), Paragraph(f"{clarity_score}", normal_style)],
            [Paragraph("Speech Emotion Score", normal_style), Paragraph(f"{speech_emotion_score}", normal_style)],
        ]

        table = Table(table_data, colWidths=[60 * mm, 90 * mm], hAlign="LEFT")
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )

        story.append(table)
        story.append(Spacer(1, 10))

        # Transcript
        story.append(Paragraph("Section 2: Transcript", header_style))
        story.append(Paragraph(transcript.replace("\n", "<br/>"), normal_style))
        story.append(Spacer(1, 10))

        # Behavioral Analysis
        story.append(Paragraph("Section 3: AI Behavioral Analysis", header_style))
        if behavioral_analysis:
            story.append(Paragraph(behavioral_analysis.replace("\n", "<br/>"), normal_style))
        else:
            story.append(Paragraph("No behavioral analysis available.", normal_style))
        story.append(Spacer(1, 10))

        # Communication Feedback
        story.append(Paragraph("Section 4: Communication Feedback", header_style))
        if communication_feedback:
            story.append(Paragraph(communication_feedback.replace("\n", "<br/>"), normal_style))
        else:
            story.append(Paragraph("No communication feedback available.", normal_style))
        story.append(Spacer(1, 10))

        # STAR suggestion
        story.append(Paragraph("Section 5: STAR Format Suggestion", header_style))
        if star_suggestion:
            story.append(Paragraph(star_suggestion.replace("\n", "<br/>"), normal_style))
        else:
            story.append(Paragraph("No STAR restructuring suggestion available.", normal_style))
        story.append(Spacer(1, 10))

        # Page break before the improved answer
        story.append(PageBreak())

        # Improved Answer
        story.append(Paragraph("Section 6: Improved Answer", header_style))
        if improved_answer:
            story.append(Paragraph(improved_answer.replace("\n", "<br/>"), emphasized_style))
        else:
            story.append(Paragraph("No improved answer was generated.", normal_style))
        story.append(Spacer(1, 10))

        # Final recommendations
        story.append(Paragraph("Section 7: Final Improvement Recommendations", header_style))
        recommendations_parts = []
        if confidence_feedback:
            recommendations_parts.append(confidence_feedback)
        if communication_feedback and communication_feedback not in recommendations_parts:
            recommendations_parts.append(communication_feedback)
        if not recommendations_parts:
            recommendations_parts.append(
                "Continue practicing your responses, focusing on clarity, structure, and confident delivery."
            )

        story.append(Paragraph("<br/><br/>".join(part.replace("\n", "<br/>") for part in recommendations_parts), normal_style))

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    except Exception as exc:
        logger.exception("PDF generation failed: %s", exc)
        return b""


if __name__ == "__main__":
    # quick smoke-run when executed directly
    sample = {
        "candidate_name": "Test Candidate",
        "date": "2026-03-01",
        "confidence_score": 78,
        "emotion": "Neutral",
        "eye_contact_score": 0.5,
        "filler_count": 2,
        "clarity_score": 0.8,
        "speech_emotion_score": 0.4,
        "transcript": "This is a short test transcript.",
        "llm_feedback": {"improved_answer": "Try focusing on the key metrics first."},
    }
    pdf_bytes = generate_pdf_report(sample)
    with open("sample_report.pdf", "wb") as fh:
        fh.write(pdf_bytes)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from __future__ import annotations

"""PDF report generation for AI Smart Interview Coach.

This module provides a single entry point `generate_pdf_report` which accepts a
structured data dictionary and returns PDF bytes suitable for sending to a
browser or saving to disk. It uses ReportLab Platypus to construct the
document in memory.
"""

import logging
from io import BytesIO
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

logger = logging.getLogger(__name__)


def generate_pdf_report(data_dict: Dict[str, Any], filename: str = "report.pdf") -> bytes:
    """Generate a professional interview report as PDF bytes.

    Args:
        data_dict: Structured analysis and feedback data.
        filename: Logical filename (used for metadata only).

    Returns:
        PDF document bytes suitable for sending to a browser or download button.
    """
    try:
        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=20 * mm,
            rightMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            title="AI Smart Interview Coach Report",
            author="AI Smart Interview Coach",
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "Title",
            parent=styles["Title"],
            fontSize=22,
            leading=26,
            alignment=1,
            spaceAfter=12,
        )
        header_style = ParagraphStyle(
            "Header",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            spaceBefore=12,
            spaceAfter=6,
        )
        normal_style = ParagraphStyle(
            "Normal",
            parent=styles["BodyText"],
            fontSize=10,
            leading=14,
            spaceAfter=4,
        )
        emphasized_style = ParagraphStyle(
            "Emphasized",
            parent=styles["BodyText"],
            fontSize=10,
            leading=14,
            from __future__ import annotations

            """PDF report generation for AI Smart Interview Coach.

            This module provides a single entry point `generate_pdf_report` which accepts a
            structured data dictionary and returns PDF bytes suitable for sending to a
            browser or saving to disk. It uses ReportLab Platypus to construct the
            document in memory.
            """

            import logging
            from io import BytesIO
            from typing import Any, Dict

            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
        if confidence_feedback:
            recommendations_parts.append(confidence_feedback)
        if communication_feedback and communication_feedback not in recommendations_parts:
            recommendations_parts.append(communication_feedback)
        if not recommendations_parts:
            recommendations_parts.append(
                "Continue practicing your responses, focusing on clarity, structure, and confident delivery."
            )

        story.append(Paragraph("<br/><br/>".join(part.replace("\n", "<br/>") for part in recommendations_parts), normal_style))

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    except Exception as exc:
        logger.exception("PDF generation failed: %s", exc)
        return b""


if __name__ == "__main__":
    from __future__ import annotations

    """PDF report generation for AI Smart Interview Coach.

    This module provides a single entry point `generate_pdf_report` which accepts a
    structured data dictionary and returns PDF bytes suitable for sending to a
    browser or saving to disk. It uses ReportLab Platypus to construct the
    document in memory.
    """

    import logging
    from io import BytesIO
    from typing import Any, Dict

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        PageBreak,
    )

    logger = logging.getLogger(__name__)


    def generate_pdf_report(data_dict: Dict[str, Any], filename: str = "report.pdf") -> bytes:
        """Generate a professional interview report as PDF bytes.

        Args:
            data_dict: Structured analysis and feedback data.
            filename: Logical filename (used for metadata only).

        Returns:
            PDF document bytes suitable for sending to a browser or download button.
        """
        try:
            buffer = BytesIO()

            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                leftMargin=20 * mm,
                rightMargin=20 * mm,
                topMargin=20 * mm,
                bottomMargin=20 * mm,
                title="AI Smart Interview Coach Report",
                author="AI Smart Interview Coach",
            )

            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                "Title",
                parent=styles["Title"],
                fontSize=22,
                leading=26,
                alignment=1,
                spaceAfter=12,
            )
            header_style = ParagraphStyle(
                "Header",
                parent=styles["Heading2"],
                fontSize=14,
                leading=18,
                spaceBefore=12,
                spaceAfter=6,
            )
            normal_style = ParagraphStyle(
                "Normal",
                parent=styles["BodyText"],
                fontSize=10,
                leading=14,
                spaceAfter=4,
            )
            emphasized_style = ParagraphStyle(
                "Emphasized",
                parent=styles["BodyText"],
                fontSize=10,
                leading=14,
                backColor=colors.whitesmoke,
                spaceBefore=4,
                spaceAfter=4,
                leftIndent=4,
                rightIndent=4,
            )

            story = []

            candidate_name = data_dict.get("candidate_name", "") or "Candidate"
            date_str = data_dict.get("date", "") or ""
            confidence_score = data_dict.get("confidence_score", 0)
            level = data_dict.get("level", "")
            emotion = data_dict.get("emotion", "")
            eye_contact_score = data_dict.get("eye_contact_score", 0)
            filler_count = data_dict.get("filler_count", 0)
            clarity_score = data_dict.get("clarity_score", 0)
            speech_emotion_score = data_dict.get("speech_emotion_score", 0)
            transcript = data_dict.get("transcript", "") or "(No transcript available)"
            llm_feedback = data_dict.get("llm_feedback") or {}

            behavioral_analysis = llm_feedback.get("behavioral_analysis", "")
            communication_feedback = llm_feedback.get("communication_feedback", "")
            confidence_feedback = llm_feedback.get("confidence_feedback", "")
            tone_analysis = llm_feedback.get("tone_analysis", "")
            star_suggestion = llm_feedback.get("star_suggestion", "")
            improved_answer = llm_feedback.get("improved_answer", "")

            # Cover / summary block
            story.append(Paragraph("AI Smart Interview Coach Report", title_style))

            summary_lines = []
            summary_lines.append(f"<b>Candidate:</b> {candidate_name}")
            if date_str:
                summary_lines.append(f"<b>Date:</b> {date_str}")
            summary_lines.append(f"<b>Overall Confidence Score:</b> {confidence_score}")
            if level:
                summary_lines.append(f"<b>Performance Level:</b> {level}")
            if tone_analysis:
                summary_lines.append(f"<b>Detected Tone:</b> {tone_analysis}")

            story.append(Paragraph("<br/>".join(summary_lines), normal_style))
            story.append(Spacer(1, 8))

            # Performance breakdown table
            story.append(Paragraph("Section 1: Performance Breakdown", header_style))

            table_data = [
                [Paragraph("<b>Metric</b>", normal_style), Paragraph("<b>Value</b>", normal_style)],
                [Paragraph("Facial Emotion", normal_style), Paragraph(str(emotion), normal_style)],
                [Paragraph("Eye Contact Score", normal_style), Paragraph(f"{eye_contact_score}", normal_style)],
                [Paragraph("Filler Count", normal_style), Paragraph(f"{filler_count}", normal_style)],
                [Paragraph("Speech Clarity Score", normal_style), Paragraph(f"{clarity_score}", normal_style)],
                [Paragraph("Speech Emotion Score", normal_style), Paragraph(f"{speech_emotion_score}", normal_style)],
            ]

            table = Table(table_data, colWidths=[60 * mm, 90 * mm], hAlign="LEFT")
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ]
                )
            )

            story.append(table)
            story.append(Spacer(1, 10))

            # Transcript
            story.append(Paragraph("Section 2: Transcript", header_style))
            story.append(Paragraph(transcript.replace("\n", "<br/>"), normal_style))
            story.append(Spacer(1, 10))

            # Behavioral Analysis
            story.append(Paragraph("Section 3: AI Behavioral Analysis", header_style))
            if behavioral_analysis:
                story.append(Paragraph(behavioral_analysis.replace("\n", "<br/>"), normal_style))
            else:
                story.append(Paragraph("No behavioral analysis available.", normal_style))
            story.append(Spacer(1, 10))

            # Communication Feedback
            story.append(Paragraph("Section 4: Communication Feedback", header_style))
            if communication_feedback:
                story.append(Paragraph(communication_feedback.replace("\n", "<br/>"), normal_style))
            else:
                story.append(Paragraph("No communication feedback available.", normal_style))
            story.append(Spacer(1, 10))

            # STAR suggestion
            story.append(Paragraph("Section 5: STAR Format Suggestion", header_style))
            if star_suggestion:
                story.append(Paragraph(star_suggestion.replace("\n", "<br/>"), normal_style))
            else:
                story.append(Paragraph("No STAR restructuring suggestion available.", normal_style))
            story.append(Spacer(1, 10))

            # Page break before the improved answer
            story.append(PageBreak())

            # Improved Answer
            story.append(Paragraph("Section 6: Improved Answer", header_style))
            if improved_answer:
                story.append(Paragraph(improved_answer.replace("\n", "<br/>"), emphasized_style))
            else:
                story.append(Paragraph("No improved answer was generated.", normal_style))
            story.append(Spacer(1, 10))

            # Final recommendations
            story.append(Paragraph("Section 7: Final Improvement Recommendations", header_style))
            recommendations_parts = []
            if confidence_feedback:
                recommendations_parts.append(confidence_feedback)
            if communication_feedback and communication_feedback not in recommendations_parts:
                recommendations_parts.append(communication_feedback)
            if not recommendations_parts:
                recommendations_parts.append(
                    "Continue practicing your responses, focusing on clarity, structure, and confident delivery."
                )

            story.append(Paragraph("<br/><br/>".join(part.replace("\n", "<br/>") for part in recommendations_parts), normal_style))

            doc.build(story)
            buffer.seek(0)
            return buffer.getvalue()
        except Exception as exc:
            logger.exception("PDF generation failed: %s", exc)
            return b""


    if __name__ == "__main__":
        # quick smoke-run when executed directly
        sample = {
            "candidate_name": "Test Candidate",
            "date": "2026-03-01",
            "confidence_score": 78,
            "emotion": "Neutral",
            "eye_contact_score": 0.5,
            "filler_count": 2,
            "clarity_score": 0.8,
            "speech_emotion_score": 0.4,
            "transcript": "This is a short test transcript.",
            "llm_feedback": {"improved_answer": "Try focusing on the key metrics first."},
        }
        pdf_bytes = generate_pdf_report(sample)
        with open("sample_report.pdf", "wb") as fh:
            fh.write(pdf_bytes)

