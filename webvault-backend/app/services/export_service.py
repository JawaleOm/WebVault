"""Export service."""

import csv
import json
import os
from pathlib import Path
from uuid import UUID

import openpyxl
from fastapi import HTTPException
from loguru import logger
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contact import Contact
from app.models.crawl import Crawl
from app.models.image import Image
from app.models.page import Page
from app.models.report import Report
from app.storage.file_manager import file_manager


class ExportService:
    """Service to generate downloadable CSV, Excel, and PDF files."""

    @staticmethod
    async def export_csv(db: AsyncSession, crawl_id: UUID, user_id: UUID) -> str:
        """Export crawl pages into a CSV file."""
        # Get pages
        res = await db.execute(
            select(Page).where(Page.crawl_id == crawl_id, Page.user_id == user_id)
        )
        pages = res.scalars().all()
        if not pages:
            raise HTTPException(status_code=404, detail="No pages found to export")

        filename = file_manager.generate_export_filename(f"crawl-{crawl_id}", "csv")
        filepath = file_manager.get_export_path(filename)

        with open(filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            # Headers
            writer.writerow(
                ["URL", "Title", "Word Count", "AI Category", "AI Tags", "AI Summary"]
            )
            # Data
            for p in pages:
                tags = ", ".join(p.ai_tags) if p.ai_tags else ""
                writer.writerow(
                    [
                        p.url,
                        p.title or "",
                        p.word_count or 0,
                        p.ai_category or "other",
                        tags,
                        p.summary or "",
                    ]
                )

        return filename

    @staticmethod
    async def export_excel(db: AsyncSession, crawl_id: UUID, user_id: UUID) -> str:
        """Export crawl data (pages, images, contacts) into multi-sheet Excel file."""
        filename = file_manager.generate_export_filename(f"crawl-{crawl_id}", "xlsx")
        filepath = file_manager.get_export_path(filename)

        wb = openpyxl.Workbook()
        # Sheet 1: Pages
        ws_pages = wb.active
        ws_pages.title = "Pages"
        ws_pages.append(
            ["URL", "Title", "Word Count", "AI Category", "AI Tags", "Summary"]
        )

        p_res = await db.execute(
            select(Page).where(Page.crawl_id == crawl_id, Page.user_id == user_id)
        )
        for p in p_res.scalars().all():
            tags = ", ".join(p.ai_tags) if p.ai_tags else ""
            ws_pages.append(
                [
                    p.url,
                    p.title or "",
                    p.word_count or 0,
                    p.ai_category or "other",
                    tags,
                    p.summary or "",
                ]
            )

        # Sheet 2: Images
        ws_imgs = wb.create_sheet(title="Images")
        ws_imgs.append(["Source URL", "Alt Text", "Width", "Height"])
        img_res = await db.execute(
            select(Image).where(Image.crawl_id == crawl_id, Image.user_id == user_id)
        )
        for img in img_res.scalars().all():
            ws_imgs.append(
                [img.src_url, img.alt_text or "", img.width or "", img.height or ""]
            )

        # Sheet 3: Contacts
        ws_contacts = wb.create_sheet(title="Contacts")
        ws_contacts.append(["Type", "Value", "Context"])
        contact_res = await db.execute(
            select(Contact).where(
                Contact.crawl_id == crawl_id, Contact.user_id == user_id
            )
        )
        for c in contact_res.scalars().all():
            ws_contacts.append([c.contact_type, c.value, c.context or ""])

        wb.save(filepath)
        return filename

    @staticmethod
    async def export_pdf(db: AsyncSession, crawl_id: UUID, user_id: UUID) -> str:
        """Export the crawl summary report as a designed PDF document."""
        # Find report
        rep_res = await db.execute(
            select(Report).where(Report.crawl_id == crawl_id, Report.user_id == user_id)
        )
        report = rep_res.scalar_one_or_none()
        if not report:
            raise HTTPException(
                status_code=404,
                detail="No report found to export. Generate report first.",
            )

        filename = file_manager.generate_export_filename(f"report-{crawl_id}", "pdf")
        filepath = file_manager.get_export_path(filename)

        doc = SimpleDocTemplate(str(filepath), pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Styles
        title_style = ParagraphStyle(
            "TitleStyle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=15,
        )
        body_style = ParagraphStyle(
            "BodyStyle", parent=styles["BodyText"], fontSize=11, spaceAfter=10
        )
        subtitle_style = ParagraphStyle(
            "SubTitleStyle",
            parent=styles["Heading2"],
            fontSize=16,
            textColor=colors.HexColor("#0F172A"),
            spaceBefore=15,
            spaceAfter=10,
        )

        # Title
        story.append(Paragraph(report.title, title_style))
        story.append(Paragraph(report.summary or "", body_style))
        story.append(Spacer(1, 10))

        # AI Insights
        story.append(Paragraph("AI Insights", subtitle_style))
        story.append(
            Paragraph(report.ai_insights or "No insights generated", body_style)
        )
        story.append(Spacer(1, 10))

        # Stats Table
        story.append(Paragraph("Crawl Statistics", subtitle_style))
        stats = report.stats or {}
        data = [
            ["Metric", "Value"],
            ["Total Pages", str(stats.get("total_pages", 0))],
            ["Crawled Pages", str(stats.get("crawled_pages", 0))],
            ["Failed Pages", str(stats.get("failed_pages", 0))],
            ["Images Extracted", str(stats.get("images_extracted", 0))],
            ["PDFs Extracted", str(stats.get("pdfs_extracted", 0))],
            ["Duration (seconds)", str(stats.get("duration_seconds", 0))],
        ]
        t = Table(data, colWidths=[200, 200])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (1, 0), colors.HexColor("#F1F5F9")),
                    ("TEXTCOLOR", (0, 0), (1, 0), colors.HexColor("#0F172A")),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#E2E8F0")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F8FAFC")],
                    ),
                ]
            )
        )
        story.append(t)

        doc.build(story)
        return filename


class SyncExportService(ExportService):
    pass
