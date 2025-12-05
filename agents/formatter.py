from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib.enums import TA_CENTER
from datetime import datetime

def create_pdf_report(report_data: dict, output_path="News_Summary_Report.pdf"):
    """
    Creates a PDF report from the news analysis data. This version is hardened
    to prevent errors from None values and consolidates summaries.
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        topMargin=72,
        bottomMargin=72,
        leftMargin=72,
        rightMargin=72
    )

    styles = getSampleStyleSheet()

    if 'CustomTitle' not in styles:
        styles.add(ParagraphStyle(
            name='CustomTitle', fontSize=24, leading=28, spaceAfter=20, alignment=TA_CENTER, textColor='#1a1a1a'
        ))
    if 'CustomHeading' not in styles:
        styles.add(ParagraphStyle(
            name='CustomHeading', fontSize=16, leading=18, spaceAfter=10, textColor='#2c3e50', fontName='Helvetica-Bold'
        ))
    if 'CustomSubheading' not in styles:
        styles.add(ParagraphStyle(
            name='CustomSubheading', fontSize=12, leading=14, spaceAfter=8, textColor='#34495e', fontName='Helvetica-Bold'
        ))

    story = []

    topic_title = str(report_data.get('topic', 'News Summary Report') or 'News Summary Report')
    story.append(Paragraph(f"News Analysis: {topic_title}", styles['CustomTitle']))

    generated_at = str(report_data.get('generated_at', datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    story.append(Paragraph(f"<i>Generated on: {generated_at}</i>", styles['Normal']))
    story.append(Spacer(1, 24))

    story.append(Paragraph("Executive Summary", styles['CustomHeading']))
    executive_summary = str(report_data.get('executive_summary', 'No executive summary available.') or 'No executive summary available.')
    story.append(Paragraph(executive_summary, styles['Normal']))
    story.append(PageBreak())

    # --- START: Consolidated Summary Section ---
    story.append(Paragraph("Detailed Event Summaries", styles['CustomHeading']))
    story.append(Spacer(1, 12))
    
    clusters = report_data.get('clusters', [])

    if not clusters:
        story.append(Paragraph("No news events were identified.", styles['Normal']))
    else:
        for i, cluster in enumerate(clusters):
            title = str(cluster.get('title', f'News Event {i+1}') or f'News Event {i+1}')
            # Use a smaller heading for each individual cluster title
            story.append(Paragraph(title, styles['CustomSubheading']))

            num_articles = len(cluster.get('articles', []))
            sentiment = str(cluster.get('sentiment', 'Unknown') or 'Unknown')
            story.append(Paragraph(
                f"<i>({num_articles} articles, Sentiment: {sentiment})</i>",
                styles['Normal']
            ))
            story.append(Spacer(1, 12))

            summary = str(cluster.get('summary', 'No summary available.') or 'No summary available.')
            story.append(Paragraph(summary, styles['Normal']))
            story.append(Spacer(1, 12))

            story.append(Paragraph("<b>Key Entities:</b>", styles['Normal']))
            entities = cluster.get('entities')

            if isinstance(entities, dict) and entities:
                has_entities = False
                for key, value in entities.items():
                    if isinstance(value, list) and value:
                        filtered_list = [str(item) for item in value if item is not None]
                        if filtered_list:
                            has_entities = True
                            item_list_str = ', '.join(filtered_list)
                            story.append(Paragraph(f"<b>{key.capitalize()}:</b> {item_list_str}", styles['Normal']))
                
                if not has_entities:
                    story.append(Paragraph("No key entities identified.", styles['Normal']))
            else:
                story.append(Paragraph("No key entities identified.", styles['Normal']))

            # Use a large spacer instead of a PageBreak
            if i < len(clusters) - 1:
                story.append(Spacer(1, 24))
    # --- END: Consolidated Summary Section ---

    try:
        doc.build(story)
        print(f"✅ Successfully created PDF report at '{output_path}'")
        return output_path
    except Exception as e:
        print(f"❌ Error creating PDF: {e}")
        raise