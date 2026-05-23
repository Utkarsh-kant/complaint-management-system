import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime

def generate_complaints_pdf_report(complaints, filename, generated_by_name="Administrator"):
    """Generates a highly polished PDF executive report of current complaints."""
    # Ensure folder path exists
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    # Page setup
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # Custom color palette (Indigo-theme matching style.css)
    primary_color = colors.HexColor("#6366f1")
    text_dark = colors.HexColor("#0f172a")
    text_muted = colors.HexColor("#6b7280")
    border_color = colors.HexColor("#e2e8f0")
    
    # Custom typography styles
    title_style = ParagraphStyle(
        name='DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=primary_color,
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        name='DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=text_muted,
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        name='SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=text_dark,
        spaceAfter=10,
        keepWithNext=True
    )
    
    th_style = ParagraphStyle(
        name='TableHeader',
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white,
        alignment=TA_LEFT
    )
    
    td_style = ParagraphStyle(
        name='TableCell',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=text_dark,
        alignment=TA_LEFT
    )

    td_desc_style = ParagraphStyle(
        name='TableDescCell',
        parent=td_style,
        fontSize=7,
        leading=9
    )

    # 1. Document Title Section
    story.append(Paragraph("Smart Complaint System", title_style))
    story.append(Paragraph(f"Executive Complaints Summary Report • Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", subtitle_style))
    story.append(Spacer(1, 10))

    # 2. Metadata Box
    meta_data = [
        [
            Paragraph(f"<b>Prepared By:</b> {generated_by_name}", td_style),
            Paragraph(f"<b>Total Logged:</b> {len(complaints)} complaints", td_style)
        ],
        [
            Paragraph("<b>Target Audience:</b> Internal Operations Committee", td_style),
            Paragraph(f"<b>Status:</b> Official System Export", td_style)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[260, 260])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 20))

    # 3. Main Data Table
    story.append(Paragraph("All Active System Tickets", h2_style))
    
    # Table columns definition
    table_headers = ["Tracking ID", "Category", "Title & Description", "Priority", "Status", "Date"]
    table_data = [[Paragraph(h, th_style) for h in table_headers]]
    
    for c in complaints:
        # Style status indicators
        status_color = "#f59e0b"
        if c.status == 'Resolved': status_color = "#10b981"
        elif c.status == 'In Progress': status_color = "#3b82f6"
        elif c.status == 'Closed': status_color = "#6b7280"
        
        priority_color = "#10b981"
        if c.priority == 'High': priority_color = "#ef4444"
        elif c.priority == 'Medium': priority_color = "#f97316"

        comp_desc = f"<b>{c.title}</b><br/><font color='#475569'>{c.description[:100]}...</font>"
        
        row = [
            Paragraph(f"<b>{c.tracking_id}</b>", td_style),
            Paragraph(c.category, td_style),
            Paragraph(comp_desc, td_desc_style),
            Paragraph(f"<font color='{priority_color}'><b>{c.priority}</b></font>", td_style),
            Paragraph(f"<font color='{status_color}'><b>{c.status}</b></font>", td_style),
            Paragraph(c.created_at.strftime("%Y-%m-%d"), td_style)
        ]
        table_data.append(row)
        
    # Table widths mapping
    col_widths = [105, 60, 195, 50, 60, 60]
    data_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    
    data_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('TOPPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#fcfcfc")]),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(data_table)
    story.append(Spacer(1, 30))
    
    # 4. Footer disclaimer
    disclaimer_style = ParagraphStyle(
        name='Disclaimer',
        fontName='Helvetica-Oblique',
        fontSize=7,
        leading=9,
        textColor=text_muted,
        alignment=TA_CENTER
    )
    story.append(Paragraph("This PDF report is generated dynamically by the Smart Complaint Management System. Confidentiality and security must be preserved in compliance with data privacy regulations.", disclaimer_style))
    
    # Compile the PDF document
    doc.build(story)
    return filename
