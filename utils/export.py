import csv
import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def export_transactions_csv(transactions):
    """
    Export transactions list to CSV format.
    """
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Date', 'Type', 'Category/Source', 'Amount (Rs.)', 'Description'])
    
    # Write rows
    for tx in transactions:
        writer.writerow([
            tx['date'].strftime('%Y-%m-%d') if hasattr(tx['date'], 'strftime') else str(tx['date']),
            tx['type'].capitalize(),
            tx['source_or_category'],
            f"{tx['amount']:.2f}",
            tx['description']
        ])
        
    output.seek(0)
    return output.getvalue()

def export_transactions_pdf(transactions, username, report_title):
    """
    Export transactions list to PDF format in-memory using ReportLab.
    """
    buffer = io.BytesIO()
    
    # Page template setup
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter,
        rightMargin=36, 
        leftMargin=36, 
        topMargin=36, 
        bottomMargin=36
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom Styles for Premium Look
    title_style = ParagraphStyle(
        name='TitleStyle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=10
    )
    
    meta_style = ParagraphStyle(
        name='MetaStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#7f8c8d'),
        spaceAfter=15
    )
    
    cell_style = ParagraphStyle(
        name='CellStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        textColor=colors.HexColor('#2c3e50')
    )
    
    header_style = ParagraphStyle(
        name='HeaderStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.white
    )
    
    # Add Document Header
    elements.append(Paragraph(f"Personal Finance Report", title_style))
    elements.append(Paragraph(f"Prepared for: {username} | Date Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}", meta_style))
    elements.append(Paragraph(f"Report Scope: {report_title}", styles['Heading3']))
    elements.append(Spacer(1, 15))
    
    # Construct Table Data
    col_widths = [70, 60, 100, 70, 240]
    
    table_data = [[
        Paragraph("Date", header_style),
        Paragraph("Type", header_style),
        Paragraph("Category", header_style),
        Paragraph("Amount (Rs.)", header_style),
        Paragraph("Description", header_style)
    ]]
    
    total_income = 0.0
    total_expense = 0.0
    
    for tx in transactions:
        amt = float(tx['amount'])
        if tx['type'] == 'income':
            total_income += amt
            amt_text = f"+Rs.{amt:.2f}"
            amt_color = colors.HexColor('#27ae60')
        else:
            total_expense += amt
            amt_text = f"-Rs.{amt:.2f}"
            amt_color = colors.HexColor('#c0392b')
            
        tx_amt_style = ParagraphStyle(
            name=f"AmtStyle_{tx['id']}_{tx['type']}",
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            textColor=amt_color
        )
        
        table_data.append([
            Paragraph(tx['date'].strftime('%Y-%m-%d') if hasattr(tx['date'], 'strftime') else str(tx['date']), cell_style),
            Paragraph(tx['type'].capitalize(), cell_style),
            Paragraph(tx['source_or_category'], cell_style),
            Paragraph(amt_text, tx_amt_style),
            Paragraph(tx['description'] or '', cell_style)
        ])
        
    # Apply Table Styling
    tx_table = Table(table_data, colWidths=col_widths)
    tx_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c3e50')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('TOPPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#bdc3c7')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8f9fa')]),
        ('TOPPADDING', (0,1), (-1,-1), 6),
        ('BOTTOMPADDING', (0,1), (-1,-1), 6),
    ]))
    elements.append(tx_table)
    elements.append(Spacer(1, 20))
    
    # Add Financial Summary Card
    net_savings = total_income - total_expense
    summary_data = [
        [Paragraph("<b>Total Income:</b>", cell_style), Paragraph(f"Rs.{total_income:.2f}", cell_style)],
        [Paragraph("<b>Total Expenses:</b>", cell_style), Paragraph(f"Rs.{total_expense:.2f}", cell_style)],
        [Paragraph("<b>Net Balance:</b>", cell_style), Paragraph(f"Rs.{net_savings:.2f}", cell_style)]
    ]
    
    summary_table = Table(summary_data, colWidths=[120, 100])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#ecf0f1')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#bdc3c7')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#bdc3c7')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
    ]))
    
    elements.append(Paragraph("Financial Summary", styles['Heading3']))
    elements.append(Spacer(1, 5))
    elements.append(summary_table)
    
    # Build Document
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
