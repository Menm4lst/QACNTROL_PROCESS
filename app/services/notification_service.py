"""Email notification service"""
import os
from typing import List
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
from sqlalchemy.orm import Session

from app.models import App, User


# SMTP Configuration (from environment variables)
SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
SMTP_FROM = os.getenv('SMTP_FROM', SMTP_USER)
SMTP_ENABLED = os.getenv('SMTP_ENABLED', 'false').lower() == 'true'


async def send_email(to: List[str], subject: str, html_body: str, plain_body: str = None):
    """Send email via SMTP"""
    if not SMTP_ENABLED:
        print(f"[SMTP DISABLED] Would send email to {to}: {subject}")
        return False
    
    if not SMTP_USER or not SMTP_PASSWORD:
        print("[ERROR] SMTP credentials not configured")
        return False
    
    try:
        message = MIMEMultipart('alternative')
        message['Subject'] = subject
        message['From'] = SMTP_FROM
        message['To'] = ', '.join(to)
        
        if plain_body:
            part1 = MIMEText(plain_body, 'plain')
            message.attach(part1)
        
        part2 = MIMEText(html_body, 'html')
        message.attach(part2)
        
        await aiosmtplib.send(
            message,
            hostname=SMTP_HOST,
            port=SMTP_PORT,
            username=SMTP_USER,
            password=SMTP_PASSWORD,
            start_tls=True
        )
        
        return True
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")
        return False


async def notify_due_apps(db: Session, due_apps: List[App]):
    """Send notification about due apps"""
    if not due_apps:
        return
    
    # Get admin users
    admins = db.query(User).filter(User.role == 'admin').all()
    if not admins:
        return
    
    admin_emails = [u.email for u in admins if u.email]
    if not admin_emails:
        return
    
    # Build email
    subject = f"⚠️ QA Control: {len(due_apps)} aplicaciones vencidas"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2 style="color: #C00000;">Aplicaciones Vencidas - Reporte Diario</h2>
        <p>Se han detectado <strong>{len(due_apps)}</strong> aplicaciones que requieren pruebas:</p>
        
        <table border="1" cellpadding="10" style="border-collapse: collapse; width: 100%;">
            <thead>
                <tr style="background-color: #366092; color: white;">
                    <th>Aplicación</th>
                    <th>Directorio</th>
                    <th>Importancia</th>
                    <th>Última Prueba</th>
                    <th>Días Vencido</th>
                </tr>
            </thead>
            <tbody>
    """
    
    from app.services import due_service
    
    for app in due_apps[:20]:  # Limit to 20 apps
        days_overdue = due_service.get_days_overdue(app)
        last_tested = app.last_tested_at.strftime('%Y-%m-%d') if app.last_tested_at else 'Nunca'
        
        # Color code by severity
        if days_overdue > 30:
            row_color = '#FFC7CE'  # Light red
        elif days_overdue > 14:
            row_color = '#FFE699'  # Light orange
        elif days_overdue > 7:
            row_color = '#FFEB9C'  # Light yellow
        else:
            row_color = '#C6EFCE'  # Light green
        
        html_body += f"""
                <tr style="background-color: {row_color};">
                    <td>{app.name}</td>
                    <td>{app.directory_group.value}</td>
                    <td>{app.importance_tier.value}</td>
                    <td>{last_tested}</td>
                    <td>{days_overdue}</td>
                </tr>
        """
    
    if len(due_apps) > 20:
        html_body += f"""
                <tr>
                    <td colspan="5" style="text-align: center; font-style: italic;">
                        ... y {len(due_apps) - 20} más
                    </td>
                </tr>
        """
    
    html_body += """
            </tbody>
        </table>
        
        <p style="margin-top: 20px;">
            <a href="http://localhost:8000/" style="background-color: #366092; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                Ver Dashboard
            </a>
        </p>
        
        <hr style="margin-top: 30px;"/>
        <p style="color: #666; font-size: 12px;">
            Este es un mensaje automático del sistema QA Control.<br/>
            Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        </p>
    </body>
    </html>
    """
    
    plain_body = f"""
QA Control - Aplicaciones Vencidas

Se han detectado {len(due_apps)} aplicaciones que requieren pruebas.

Por favor, ingresa al sistema para ver más detalles:
http://localhost:8000/

Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}
    """
    
    await send_email(admin_emails, subject, html_body, plain_body)


async def notify_test_run_created(db: Session, app: App, test_run_result: str, tester: str):
    """Send notification when a test run is created"""
    # Get admin users
    admins = db.query(User).filter(User.role == 'admin').all()
    if not admins:
        return
    
    admin_emails = [u.email for u in admins if u.email]
    if not admin_emails:
        return
    
    # Determine emoji and color based on result
    if test_run_result == 'PASS':
        emoji = '✅'
        color = '#28A745'
        status_text = 'EXITOSO'
    elif test_run_result == 'FAIL':
        emoji = '❌'
        color = '#DC3545'
        status_text = 'FALLIDO'
    else:
        emoji = '⚠️'
        color = '#FFC107'
        status_text = 'CON ADVERTENCIAS'
    
    subject = f"{emoji} Test {status_text}: {app.name}"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2 style="color: {color};">{emoji} Nuevo Test Registrado</h2>
        
        <div style="background-color: #f5f5f5; padding: 15px; border-left: 4px solid {color};">
            <p><strong>Aplicación:</strong> {app.name}</p>
            <p><strong>Resultado:</strong> {test_run_result}</p>
            <p><strong>Tester:</strong> {tester}</p>
            <p><strong>Fecha:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>
        
        <p style="margin-top: 20px;">
            <a href="http://localhost:8000/apps/{app.id}" style="background-color: #366092; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                Ver Detalles
            </a>
        </p>
        
        <hr style="margin-top: 30px;"/>
        <p style="color: #666; font-size: 12px;">
            Este es un mensaje automático del sistema QA Control.
        </p>
    </body>
    </html>
    """
    
    plain_body = f"""
{emoji} Nuevo Test Registrado

Aplicación: {app.name}
Resultado: {test_run_result}
Tester: {tester}
Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}

Ver detalles: http://localhost:8000/apps/{app.id}
    """
    
    await send_email(admin_emails, subject, html_body, plain_body)
