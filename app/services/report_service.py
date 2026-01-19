"""Report generation service"""
from typing import List
from datetime import datetime, date
from io import BytesIO
from sqlalchemy.orm import Session
from sqlalchemy import func
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from app.models import App, TestRun, AppStatus, Lifecycle, ImportanceTier
from app.services import due_service


def generate_apps_excel(db: Session) -> BytesIO:
    """Generate Excel report with all apps"""
    apps = db.query(App).order_by(App.name).all()
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Aplicaciones"
    
    # Headers
    headers = ["ID", "Nombre", "Ruta", "Directorio", "Importancia", "Estado", "Ciclo de Vida", 
               "Última Prueba", "Revalidar cada (días)", "Próximo Vencimiento", "Días Vencido"]
    ws.append(headers)
    
    # Style headers
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Data rows
    for app in apps:
        days_overdue = due_service.get_days_overdue(app)
        ws.append([
            app.id,
            app.name,
            app.path,
            app.directory_group.value,
            app.importance_tier.value,
            app.status.value,
            app.lifecycle.value,
            app.last_tested_at.strftime('%Y-%m-%d') if app.last_tested_at else '-',
            app.revalidate_every_days,
            app.next_due_at.strftime('%Y-%m-%d') if app.next_due_at else '-',
            days_overdue if days_overdue > 0 else 0
        ])
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def generate_due_apps_excel(db: Session) -> BytesIO:
    """Generate Excel report with due apps only"""
    due_apps = due_service.calculate_due_apps(db)
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Apps Vencidas"
    
    # Headers
    headers = ["ID", "Nombre", "Directorio", "Importancia", "Estado", "Última Prueba", 
               "Próximo Vencimiento", "Días Vencido"]
    ws.append(headers)
    
    # Style headers
    header_fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Data rows
    for app in due_apps:
        days_overdue = due_service.get_days_overdue(app)
        
        # Color code by days overdue
        row = [
            app.id,
            app.name,
            app.directory_group.value,
            app.importance_tier.value,
            app.status.value,
            app.last_tested_at.strftime('%Y-%m-%d') if app.last_tested_at else '-',
            app.next_due_at.strftime('%Y-%m-%d') if app.next_due_at else '-',
            days_overdue
        ]
        ws.append(row)
        
        # Apply color to last row based on days overdue
        row_idx = ws.max_row
        if days_overdue > 30:
            fill_color = "C00000"  # Red
        elif days_overdue > 14:
            fill_color = "FF6600"  # Orange
        elif days_overdue > 7:
            fill_color = "FFCC00"  # Yellow
        else:
            fill_color = "92D050"  # Light green
        
        for cell in ws[row_idx]:
            cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def generate_app_test_history_excel(db: Session, app_id: int) -> BytesIO:
    """Generate Excel report with test history for an app"""
    app = db.query(App).filter(App.id == app_id).first()
    if not app:
        raise ValueError("App not found")
    
    test_runs = db.query(TestRun).filter(TestRun.app_id == app_id).order_by(TestRun.tested_at.desc()).all()
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Historial Tests"
    
    # Title
    ws.append([f"Historial de Tests - {app.name}"])
    ws.merge_cells('A1:G1')
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].alignment = Alignment(horizontal="center")
    
    ws.append([])  # Empty row
    
    # Headers
    headers = ["Fecha", "Tester", "Resultado", "Ambiente", "KB Version", "Detalle", "Evidencia"]
    ws.append(headers)
    
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for cell in ws[3]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Data rows
    for run in test_runs:
        ws.append([
            run.tested_at.strftime('%Y-%m-%d %H:%M'),
            run.tester,
            run.result.value,
            run.environment or '-',
            run.kb_version or '-',
            run.detail,
            run.evidence or '-'
        ])
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 60)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def generate_executive_summary_pdf(db: Session) -> BytesIO:
    """Generate PDF executive summary"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    # Add title
    title = Paragraph("QA Control System - Resumen Ejecutivo", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.2*inch))
    
    # Date
    date_text = Paragraph(f"<b>Fecha:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal'])
    elements.append(date_text)
    elements.append(Spacer(1, 0.3*inch))
    
    # Statistics
    total_apps = db.query(func.count(App.id)).scalar()
    due_apps = len(due_service.calculate_due_apps(db))
    pending_count = db.query(func.count(App.id)).filter(App.status == AppStatus.PENDING).scalar()
    ok_count = db.query(func.count(App.id)).filter(App.status == AppStatus.OK).scalar()
    fail_count = db.query(func.count(App.id)).filter(App.status == AppStatus.FAIL).scalar()
    
    # Summary table
    summary_data = [
        ['Métrica', 'Valor'],
        ['Total de Aplicaciones', str(total_apps)],
        ['Aplicaciones Vencidas', str(due_apps)],
        ['Estado: Pendiente', str(pending_count)],
        ['Estado: OK', str(ok_count)],
        ['Estado: FAIL', str(fail_count)],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 0.5*inch))
    
    # Critical apps due
    if due_apps > 0:
        critical_title = Paragraph("<b>Aplicaciones Críticas Vencidas:</b>", styles['Heading2'])
        elements.append(critical_title)
        elements.append(Spacer(1, 0.2*inch))
        
        critical_apps = db.query(App).filter(
            App.importance_tier == ImportanceTier.ESSENTIAL,
            App.lifecycle.in_([Lifecycle.ACTIVE, Lifecycle.DEPRECATED])
        ).filter(
            (App.status == AppStatus.PENDING) | (App.next_due_at <= date.today())
        ).order_by(App.next_due_at).limit(10).all()
        
        if critical_apps:
            apps_data = [['Nombre', 'Directorio', 'Última Prueba', 'Días Vencido']]
            
            for app in critical_apps:
                days_overdue = due_service.get_days_overdue(app)
                apps_data.append([
                    app.name[:30],
                    app.directory_group.value,
                    app.last_tested_at.strftime('%Y-%m-%d') if app.last_tested_at else 'Nunca',
                    str(days_overdue)
                ])
            
            apps_table = Table(apps_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1*inch])
            apps_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#C00000')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(apps_table)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def get_dashboard_stats(db: Session) -> dict:
    """Get statistics for dashboard charts"""
    # Status distribution
    status_dist = {}
    for status in AppStatus:
        count = db.query(func.count(App.id)).filter(App.status == status).scalar()
        status_dist[status.value] = count
    
    # Tier distribution
    tier_dist = {}
    for tier in ImportanceTier:
        count = db.query(func.count(App.id)).filter(App.importance_tier == tier).scalar()
        tier_dist[tier.value] = count
    
    # Lifecycle distribution
    lifecycle_dist = {}
    for lifecycle in Lifecycle:
        count = db.query(func.count(App.id)).filter(App.lifecycle == lifecycle).scalar()
        lifecycle_dist[lifecycle.value] = count
    
    # Directory distribution
    from app.models import DirectoryGroup
    directory_dist = {}
    for directory in DirectoryGroup:
        count = db.query(func.count(App.id)).filter(App.directory_group == directory).scalar()
        directory_dist[directory.value] = count
    
    # Test runs timeline (last 30 days)
    from datetime import timedelta
    thirty_days_ago = datetime.now() - timedelta(days=30)
    test_runs = db.query(
        func.date(TestRun.tested_at).label('date'),
        func.count(TestRun.id).label('count')
    ).filter(
        TestRun.tested_at >= thirty_days_ago
    ).group_by(
        func.date(TestRun.tested_at)
    ).order_by('date').all()
    
    timeline_data = {str(row.date): row.count for row in test_runs}
    
    # Critical due apps
    critical_due = db.query(App).filter(
        App.importance_tier == ImportanceTier.ESSENTIAL,
        App.lifecycle.in_([Lifecycle.ACTIVE, Lifecycle.DEPRECATED])
    ).filter(
        (App.status == AppStatus.PENDING) | (App.next_due_at <= date.today())
    ).order_by(App.next_due_at).limit(10).all()
    
    critical_due_list = []
    for app in critical_due:
        days_overdue = due_service.get_days_overdue(app)
        critical_due_list.append({
            'id': app.id,
            'name': app.name,
            'directory': app.directory_group.value,
            'days_overdue': days_overdue,
            'status': app.status.value
        })
    
    return {
        'status_distribution': status_dist,
        'tier_distribution': tier_dist,
        'lifecycle_distribution': lifecycle_dist,
        'directory_distribution': directory_dist,
        'test_timeline': timeline_data,
        'critical_due_apps': critical_due_list
    }
