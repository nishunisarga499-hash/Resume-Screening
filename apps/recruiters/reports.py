import csv
import io
from datetime import datetime

from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def export_applications_csv(applications):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="applications_{datetime.now():%Y%m%d}.csv"'
    writer = csv.writer(response)
    writer.writerow([
        'ID', 'Candidate', 'Job', 'Company', 'Match Score', 'Rank', 'Status', 'Applied At',
    ])
    for app in applications:
        writer.writerow([
            app.id,
            app.candidate.full_name or app.candidate.user.username,
            app.job.title,
            app.job.company.name,
            app.match_score,
            app.rank or '',
            app.get_status_display(),
            app.created_at.strftime('%Y-%m-%d %H:%M'),
        ])
    return response


def export_applications_pdf(applications, title='Applications Report'):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(title, styles['Title']),
        Spacer(1, 12),
        Paragraph(f'Generated: {datetime.now():%Y-%m-%d %H:%M}', styles['Normal']),
        Spacer(1, 20),
    ]

    data = [['Candidate', 'Job', 'Score', 'Rank', 'Status']]
    for app in applications:
        data.append([
            app.candidate.full_name or app.candidate.user.username,
            app.job.title,
            f'{app.match_score:.1f}%',
            str(app.rank or '-'),
            app.get_status_display(),
        ])

    table = Table(data, colWidths=[120, 150, 60, 50, 80])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4361ee')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="applications_{datetime.now():%Y%m%d}.pdf"'
    return response
