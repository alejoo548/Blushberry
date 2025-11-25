import io
import os
import re
import uuid
import pathlib
import hashlib
from functools import wraps
from datetime import datetime, timedelta
from flask import (
    Flask,
    render_template,
    render_template_string,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
    get_flashed_messages,
    send_file,
)
from flask_mysqldb import MySQL
from flask_mail import Mail, Message
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import MySQLdb.cursors
import requests
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google_auth_oauthlib.flow import Flow
from dotenv import load_dotenv
from PIL import Image
from itsdangerous import URLSafeTimedSerializer

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "fallback-secret-key-change-me")

csrf = CSRFProtect(app)
app.config['WTF_CSRF_ENABLED'] = False

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

app.config["MYSQL_HOST"] = os.getenv("MYSQL_HOST", "localhost")
app.config["MYSQL_USER"] = os.getenv("MYSQL_USER", "root")
app.config["MYSQL_PASSWORD"] = os.getenv("MYSQL_PASSWORD", "")
app.config["MYSQL_DB"] = os.getenv("MYSQL_DB", "blushberydb")
mysql = MySQL(app)

app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.gmail.com")
app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", 587))
app.config["MAIL_USE_TLS"] = os.getenv("MAIL_USE_TLS", "True") == "True"
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = (
    os.getenv("MAIL_DEFAULT_SENDER_NAME", "Blushberry Support"),
    os.getenv("MAIL_DEFAULT_SENDER_EMAIL", app.config["MAIL_USERNAME"]),
)
mail = Mail(app)

# ...............................................................

app.config["RECAPTCHA_SITE_KEY"] = os.getenv("RECAPTCHA_SITE_KEY")
app.config["RECAPTCHA_SECRET_KEY"] = os.getenv("RECAPTCHA_SECRET_KEY")

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

app.config["PAYPAL_CLIENT_ID"] = os.getenv("PAYPAL_CLIENT_ID")
app.config["PAYPAL_CLIENT_SECRET"] = os.getenv("PAYPAL_CLIENT_SECRET")
app.config["PAYPAL_API_BASE_URL"] = os.getenv("PAYPAL_API_BASE_URL", "https://api.sandbox.paypal.com")

APP_BASE_URL = os.getenv("APP_BASE_URL", "http://localhost:5000")

os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

serializer = URLSafeTimedSerializer(app.secret_key)

client_secrets_config = {
    "web": {
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": [f"{APP_BASE_URL}/callback"],
    }
}

# ...............................................................


def generate_recovery_token(email):
    return serializer.dumps(email, salt='password-recovery-salt')


def confirm_recovery_token(token, expiration=3600):
    try:
        email = serializer.loads(token, salt='password-recovery-salt', max_age=expiration)
        return email
    except:
        return None


# ...............................................................


def verify_recaptcha(response_token):
    secret_key = app.config["RECAPTCHA_SECRET_KEY"]
    payload = {"secret": secret_key, "response": response_token}
    try:
        response = requests.post(
            "https://www.google.com/recaptcha/api/siteverify", data=payload
        )
        result = response.json()
        return result.get("success", False)
    except Exception as e:
        print(f"Error verificando reCAPTCHA: {e}")
        return False


# ...............................................................


def save_image_secure(file, folder="uploads"):
    if not file or file.filename == "":
        raise Exception("No file provided")

    allowed_mimes = ['image/jpeg', 'image/png', 'image/gif']
    if file.content_type not in allowed_mimes:
        raise Exception("Invalid file type. Only JPG, JPEG, PNG, GIF allowed.")

    allowed_extensions = {"jpg", "jpeg", "png", "gif"}
    filename = file.filename.lower()
    if not any(filename.endswith(f".{ext}") for ext in allowed_extensions):
        raise Exception("Invalid file extension. Only JPG, JPEG, PNG, GIF allowed.")

    try:
        img = Image.open(file)
        img.verify()
        file.seek(0)
        
        img = Image.open(file)
        if img.format.lower() not in ['jpeg', 'png', 'gif']:
            raise Exception("Invalid image format detected")
        file.seek(0)
        
    except Exception as e:
        raise Exception(f"Invalid or corrupted image file: {str(e)}")

    file_extension = filename.rsplit(".", 1)[1]
    unique_filename = f"{uuid.uuid4().hex}.{file_extension}"

    folder_path = os.path.join(app.root_path, "static", folder)
    os.makedirs(folder_path, exist_ok=True)

    file_path = os.path.join(folder_path, unique_filename)
    file.save(file_path)

    return f"{folder}/{unique_filename}"


# ...............................................................


def enviar_notificacion_mensaje_nuevo(
    destinatario_email, destinatario_nombre, mensaje_data
):
    try:
        tipo = "Admin" if mensaje_data["tipo_contacto"] == "admin" else "Vendedor"

        email_html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            background: #f4f4f4;
            margin: 0;
            padding: 0;
        }}
        .email-container {{
            max-width: 600px;
            margin: 20px auto;
            background: #fff;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #D43F54 0%, #b8354a 100%);
            color: #fff;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .header p {{
            margin: 10px 0 0;
            font-size: 16px;
            opacity: 0.9;
        }}
        .content {{
            padding: 30px;
            line-height: 1.6;
            color: #333;
        }}
        .badge {{
            background: #D43F54;
            color: #fff;
            padding: 8px 16px;
            border-radius: 20px;
            display: inline-block;
            margin-bottom: 20px;
            font-weight: 700;
        }}
        .message-box {{
            background: #f8f9fa;
            border-left: 4px solid #D43F54;
            padding: 20px;
            margin: 25px 0;
            border-radius: 5px;
        }}
        .info-row {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #dee2e6;
        }}
        .info-row:last-child {{
            border-bottom: none;
        }}
        .label {{
            font-weight: 600;
            color: #555;
        }}
        .value {{
            color: #333;
        }}
        .btn {{
            display: inline-block;
            background: #D43F54;
            color: #fff;
            padding: 12px 30px;
            text-decoration: none;
            border-radius: 5px;
            margin-top: 20px;
            font-weight: 600;
        }}
        .footer {{
            background: #2d2d2d;
            color: #fff;
            padding: 20px;
            text-align: center;
            font-size: 14px;
        }}
        .footer p {{
            margin: 5px 0;
        }}
    </style>
</head>
<body>
    <div class="email-container">
        <div class="header">
            <h1>💄 Blushberry</h1>
            <p>Nuevo Mensaje de Contacto</p>
        </div>
        <div class="content">
            <span class="badge">🔔 NUEVO MENSAJE</span>
            <h2 style="color: #333; margin-top: 10px;">Hola {destinatario_nombre},</h2>
            <p>Has recibido un nuevo mensaje de contacto en Blushberry.</p>
            
            <div class="message-box">
                <div class="info-row">
                    <span class="label">De:</span>
                    <span class="value">{mensaje_data['nombre']}</span>
                </div>
                <div class="info-row">
                    <span class="label">Email:</span>
                    <span class="value">{mensaje_data['email']}</span>
                </div>
                <div class="info-row">
                    <span class="label">Asunto:</span>
                    <span class="value">{mensaje_data['asunto']}</span>
                </div>
                <div class="info-row">
                    <span class="label">Tipo:</span>
                    <span class="value">{tipo}</span>
                </div>
            </div>
            
            <p><strong>Mensaje:</strong></p>
            <div style="background: #fff; border: 1px solid #dee2e6; padding: 15px; border-radius: 5px;">
                {mensaje_data['mensaje']}
            </div>
            
            <div style="text-align: center;">
                <a href="{APP_BASE_URL}/responder_mensaje/{mensaje_data['mensaje_id']}" class="btn">
                    Ver y Responder Mensaje
                </a>
            </div>
            
            <p style="margin-top: 25px; color: #666; font-size: 14px;">
                Por favor responde lo antes posible para mantener una buena experiencia del cliente.
            </p>
        </div>
        <div class="footer">
            <p><strong>Blushberry</strong></p>
            <p>Tu tienda de belleza en línea</p>
            <p style="margin-top: 15px; opacity: 0.8;">© 2025 Blushberry. Todos los derechos reservados.</p>
        </div>
    </div>
</body>
</html>
"""

        msg = Message(
            subject=f"🔔 Nuevo mensaje: {mensaje_data['asunto']} - Blushberry",
            recipients=[destinatario_email],
            html=email_html,
        )

        mail.send(msg)
        print(f"✅ Notificación enviada a {destinatario_email}")
        return True

    except Exception as e:
        print(f"❌ Error enviando notificación: {e}")
        import traceback

        traceback.print_exc()
        return False


# ...............................................................


def enviar_notificacion_respuesta(
    usuario_email, usuario_nombre, mensaje_data, respuesta_texto, respondido_por
):
    try:
        email_html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            background: #f4f4f4;
            margin: 0;
            padding: 0;
        }}
        .email-container {{
            max-width: 600px;
            margin: 20px auto;
            background: #fff;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #D43F54 0%, #b8354a 100%);
            color: #fff;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .header p {{
            margin: 10px 0 0;
            font-size: 16px;
            opacity: 0.9;
        }}
        .content {{
            padding: 30px;
            line-height: 1.6;
            color: #333;
        }}
        .badge {{
            background: #28a745;
            color: #fff;
            padding: 8px 16px;
            border-radius: 20px;
            display: inline-block;
            margin-bottom: 20px;
            font-weight: 700;
        }}
        .reply-box {{
            background: #e7f3ff;
            border-left: 4px solid #0066cc;
            padding: 20px;
            margin: 25px 0;
            border-radius: 5px;
        }}
        .original-message {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            font-size: 14px;
            color: #666;
        }}
        .btn {{
            display: inline-block;
            background: #D43F54;
            color: #fff;
            padding: 12px 30px;
            text-decoration: none;
            border-radius: 5px;
            margin-top: 20px;
            font-weight: 600;
        }}
        .footer {{
            background: #2d2d2d;
            color: #fff;
            padding: 20px;
            text-align: center;
            font-size: 14px;
        }}
        .footer p {{
            margin: 5px 0;
        }}
    </style>
</head>
<body>
    <div class="email-container">
        <div class="header">
            <h1>💄 Blushberry</h1>
            <p>Respuesta a tu Mensaje</p>
        </div>
        <div class="content">
            <span class="badge">✅ RESPUESTA RECIBIDA</span>
            <h2 style="color: #333; margin-top: 10px;">Hola {usuario_nombre},</h2>
            <p>Has recibido una respuesta a tu mensaje: "<strong>{mensaje_data['asunto']}</strong>"</p>
            
            <div class="reply-box">
                <p style="margin: 0 0 10px 0; font-weight: 600; color: #0066cc;">
                    Respuesta de {respondido_por}:
                </p>
                <p style="margin: 0;">
                    {respuesta_texto}
                </p>
            </div>
            
            <div class="original-message">
                <p style="margin: 0 0 10px 0; font-weight: 600;">Tu mensaje original:</p>
                <p style="margin: 0;">
                    {mensaje_data['mensaje']}
                </p>
            </div>
            
            <div style="text-align: center;">
                <a href="{APP_BASE_URL}/contacto" class="btn">
                    Enviar Nuevo Mensaje
                </a>
            </div>
            
            <p style="margin-top: 25px; color: #666; font-size: 14px;">
                Si tienes más preguntas, no dudes en contactarnos nuevamente.
            </p>
        </div>
        <div class="footer">
            <p><strong>Blushberry</strong></p>
            <p>Tu tienda de belleza en línea</p>
            <p style="margin-top: 15px; opacity: 0.8;">© 2025 Blushberry. Todos los derechos reservados.</p>
        </div>
    </div>
</body>
</html>
"""

        msg = Message(
            subject=f"✅ Respuesta: {mensaje_data['asunto']} - Blushberry",
            recipients=[usuario_email],
            html=email_html,
        )

        mail.send(msg)
        print(f"✅ Notificación de respuesta enviada a {usuario_email}")
        return True

    except Exception as e:
        print(f"❌ Error enviando notificación de respuesta: {e}")
        import traceback

        traceback.print_exc()
        return False


# ...............................................................


def send_order_confirmation_email(order, order_items, user_email):
    try:
        items_html = ""
        for item in order_items:
            nombre_producto = item.get('nombre_producto', item.get('nombre', 'Producto'))
            items_html += f"""
            <tr>
                <td style="padding:18px 20px;border-bottom:1px solid #f0f0f0;">
                    <div style="font-weight:600;color:#1a1a1a;margin-bottom:6px;font-size:15px;">{nombre_producto}</div>
                    <div style="font-size:13px;color:#888;">Cantidad: {item['cantidad']}</div>
                </td>
                <td style="padding:18px 20px;border-bottom:1px solid #f0f0f0;text-align:right;">
                    <div style="font-weight:700;font-size:17px;color:#1a1a1a;">${float(item['subtotal']):.2f}</div>
                    <div style="font-size:13px;color:#888;">${float(item['precio_unitario']):.2f} c/u</div>
                </td>
            </tr>"""

        email_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Playfair+Display:wght@400;700&display=swap" rel="stylesheet">
</head>
<body style="margin:0;padding:0;font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;background-color:#fafafa;">
    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#fafafa;padding:40px 20px;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;background-color:#ffffff;border-radius:16px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">
                    
                    <!-- Header -->
                    <tr>
                        <td style="background:linear-gradient(135deg, #ffd6d9 0%, #fce4dc 100%);padding:50px 40px;text-align:center;">
                            <h1 style="margin:0;font-family:'Playfair Display',Georgia,serif;font-size:48px;font-weight:700;color:#1a1a1a;letter-spacing:1px;">Blushberry</h1>
                            <p style="margin:12px 0 0;font-size:12px;letter-spacing:3px;text-transform:uppercase;color:#666;font-weight:400;">Belleza Etérea</p>
                        </td>
                    </tr>
                    
                    <!-- Success Icon -->
                    <tr>
                        <td style="padding:40px 40px 20px;text-align:center;">
                            <div style="width:90px;height:90px;margin:0 auto 20px;background-color:#d4f4dd;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;">
                                <span style="font-size:50px;line-height:1;">✓</span>
                            </div>
                            <div style="display:inline-block;padding:10px 24px;background-color:#d4f4dd;border-radius:25px;margin-bottom:20px;">
                                <span style="color:#16a34a;font-size:12px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;">Pedido Confirmado</span>
                            </div>
                        </td>
                    </tr>
                    
                    <!-- Title -->
                    <tr>
                        <td style="padding:0 40px 40px;text-align:center;">
                            <h2 style="margin:0 0 12px;font-family:'Playfair Display',Georgia,serif;font-size:32px;font-weight:700;color:#1a1a1a;">¡Gracias por tu compra!</h2>
                            <p style="margin:0;font-size:16px;color:#666;line-height:1.6;">Tu pago ha sido procesado exitosamente</p>
                        </td>
                    </tr>
                    
                    <!-- Order Info Box -->
                    <tr>
                        <td style="padding:0 40px 30px;">
                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#f9f9f9;border-radius:12px;overflow:hidden;">
                                <tr>
                                    <td style="padding:20px 25px;border-bottom:1px solid #e5e5e5;">
                                        <table width="100%" cellpadding="0" cellspacing="0" border="0">
                                            <tr>
                                                <td style="font-size:12px;color:#888;text-transform:uppercase;letter-spacing:1px;font-weight:600;">Número de Orden</td>
                                                <td align="right" style="font-size:15px;color:#1a1a1a;font-weight:700;">#{order['id']}</td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding:20px 25px;border-bottom:1px solid #e5e5e5;">
                                        <table width="100%" cellpadding="0" cellspacing="0" border="0">
                                            <tr>
                                                <td style="font-size:12px;color:#888;text-transform:uppercase;letter-spacing:1px;font-weight:600;">Fecha</td>
                                                <td align="right" style="font-size:15px;color:#1a1a1a;font-weight:600;">{order['fecha_creacion'].strftime('%d/%m/%Y %I:%M %p')}</td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding:20px 25px;border-bottom:1px solid #e5e5e5;">
                                        <table width="100%" cellpadding="0" cellspacing="0" border="0">
                                            <tr>
                                                <td style="font-size:12px;color:#888;text-transform:uppercase;letter-spacing:1px;font-weight:600;">Método de Pago</td>
                                                <td align="right" style="font-size:15px;color:#1a1a1a;font-weight:600;">PayPal</td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding:20px 25px;">
                                        <table width="100%" cellpadding="0" cellspacing="0" border="0">
                                            <tr>
                                                <td style="font-size:12px;color:#888;text-transform:uppercase;letter-spacing:1px;font-weight:600;">Estado</td>
                                                <td align="right" style="font-size:15px;color:#16a34a;font-weight:700;">✓ Pagado</td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                    
                    <!-- Products Section -->
                    <tr>
                        <td style="padding:30px 40px 20px;">
                            <h3 style="margin:0 0 20px;font-family:'Playfair Display',Georgia,serif;font-size:24px;font-weight:700;color:#1a1a1a;">Productos</h3>
                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#fafafa;border-radius:12px;overflow:hidden;">
                                {items_html}
                            </table>
                        </td>
                    </tr>
                    
                    <!-- Total Box -->
                    <tr>
                        <td style="padding:0 40px 40px;">
                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background:linear-gradient(135deg, #ffd6d9 0%, #fce4dc 100%);border-radius:12px;padding:30px;">
                                <tr>
                                    <td align="right">
                                        <div style="font-size:13px;letter-spacing:2px;text-transform:uppercase;color:#666;margin-bottom:8px;font-weight:600;">Total Pagado</div>
                                        <div style="font-family:'Playfair Display',Georgia,serif;font-size:42px;font-weight:700;color:#1a1a1a;">${float(order['total']):.2f}</div>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                    
                    <!-- Help Text -->
                    <tr>
                        <td style="padding:30px 40px 40px;text-align:center;border-top:1px solid #f0f0f0;">
                            <p style="margin:0;font-size:14px;color:#888;line-height:1.8;">
                                ¿Necesitas ayuda? Contáctanos en<br>
                                <a href="mailto:support@blushberry.com" style="color:#d8a48f;text-decoration:none;font-weight:600;">support@blushberry.com</a>
                            </p>
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td style="background-color:#1a1a1a;padding:35px 40px;text-align:center;">
                            <h4 style="margin:0 0 8px;font-family:'Playfair Display',Georgia,serif;font-size:22px;font-weight:700;color:#ffffff;">Blushberry</h4>
                            <p style="margin:0 0 15px;font-size:13px;color:#999;">Tu tienda de belleza en línea</p>
                            <p style="margin:0;font-size:12px;color:#666;">© 2025 Blushberry. Todos los derechos reservados.</p>
                        </td>
                    </tr>
                    
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""

        msg = Message(
            subject=f'✨ Confirmación de Pedido #{order["id"]} - Blushberry',
            recipients=[user_email],
            html=email_html,
        )
        mail.send(msg)

        print(f"✅ Email de confirmación enviado a {user_email}")
        return True

    except Exception as e:
        print(f"\n{'='*60}")
        print(f"❌ ERROR: No se pudo enviar email a {user_email}")
        print(f"❌ Razón: {str(e)}")
        print(f"❌ ID de Orden: {order['id']}")
        print(f"❌ ACCIÓN RECOMENDADA: Enviar factura manualmente")
        print(f"{'='*60}\n")
        import traceback

        traceback.print_exc()
        return True


# ...............................................................


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session or "loggedin" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("home"))
        return f(*args, **kwargs)

    return decorated_function


# ...............................................................


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session or "loggedin" not in session:
            flash("Please log in.", "warning")
            return redirect(url_for("home"))
        if session.get("rol") != "admin":
            flash("You do not have permission to view this page.", "danger")
            return redirect(url_for("home"))
        return f(*args, **kwargs)

    return decorated_function


# ...............................................................


def seller_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session or "loggedin" not in session:
            flash("Please log in.", "warning")
            return redirect(url_for("home"))
        if session.get("rol") not in ["admin", "vendedor"]:
            flash("You do not have permission to view this page.", "danger")
            return redirect(url_for("home"))

        # Check if seller has completed setup
        if session.get("rol") == "vendedor":
            pass

        return f(*args, **kwargs)

    return decorated_function


# ...............................................................


@app.context_processor
def inject_recaptcha():
    return dict(recaptcha_site_key=app.config["RECAPTCHA_SITE_KEY"])


# ...............................................................


@app.route("/login/google")
def login_google():
    try:
        flow = Flow.from_client_config(
            client_secrets_config,
            scopes=[
                "openid",
                "https://www.googleapis.com/auth/userinfo.email",
                "https://www.googleapis.com/auth/userinfo.profile",
            ],
            redirect_uri=url_for("callback", _external=True),
        )

        authorization_url, state = flow.authorization_url(
            access_type="offline", include_granted_scopes="true"
        )

        session["state"] = state

        return redirect(authorization_url)

    except Exception as e:
        print(f"Error en login_google: {e}")
        flash("Error connecting with Google. Please try again.", "danger")
        return redirect(url_for("home"))


# ...............................................................


@app.route("/callback")
def callback():
    try:
        if request.args.get("state") != session.get("state"):
            flash("Invalid state parameter. Please try again.", "danger")
            return redirect(url_for("home"))

        flow = Flow.from_client_config(
            client_secrets_config,
            scopes=[
                "openid",
                "https://www.googleapis.com/auth/userinfo.email",
                "https://www.googleapis.com/auth/userinfo.profile",
            ],
            redirect_uri=url_for("callback", _external=True),
            state=session["state"],
        )

        flow.fetch_token(authorization_response=request.url)

        credentials = flow.credentials

        request_google = google_requests.Request()
        id_info = id_token.verify_oauth2_token(
            credentials.id_token, request_google, GOOGLE_CLIENT_ID
        )

        google_id = id_info.get("sub")
        email = id_info.get("email")
        nombre = id_info.get("given_name", "")
        apellido = id_info.get("family_name", "")

        nombre_usuario = email.split("@")[0]

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM usuarios WHERE correo = %s", (email,))
        account = cursor.fetchone()

        if account:
            session["loggedin"] = True
            session["username"] = account["nombre_usuario"]
            session["rol"] = account["rol"]
            session["tipo_registro"] = account.get("tipo_registro", "normal")

            cursor.close()
            flash("Welcome back!", "success")

            if account["rol"] == "admin":
                return redirect(url_for("dashboard"))
            elif account["rol"] == "vendedor":
                # Check if business name is set
                if account.get("nombre_negocio"):
                    session["nombre_negocio"] = account["nombre_negocio"]
                    return redirect(url_for("seller_dashboard"))
                else:
                    return redirect(url_for("seller_setup"))
            else:
                return redirect(url_for("home"))

        else:
            cursor.execute(
                "SELECT * FROM usuarios WHERE nombre_usuario = %s", (nombre_usuario,)
            )
            existing_user = cursor.fetchone()

            if existing_user:
                contador = 1
                while existing_user:
                    nuevo_nombre_usuario = f"{nombre_usuario}{contador}"
                    cursor.execute(
                        "SELECT * FROM usuarios WHERE nombre_usuario = %s",
                        (nuevo_nombre_usuario,),
                    )
                    existing_user = cursor.fetchone()
                    contador += 1
                nombre_usuario = nuevo_nombre_usuario

            cursor.execute(
                """
                INSERT INTO usuarios (nombre, apellido, nombre_usuario, correo, password, rol, tipo_registro) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
                (nombre, apellido, nombre_usuario, email, None, "usuario", "google"),
            )

            mysql.connection.commit()
            cursor.close()

            session["loggedin"] = True
            session["username"] = nombre_usuario
            session["rol"] = "usuario"
            session["tipo_registro"] = "google"

            flash("Account created successfully! Welcome!", "success")
            return redirect(url_for("home"))

    except Exception as e:
        print(f"Error en callback: {e}")
        import traceback

        traceback.print_exc()
        flash("Error during authentication. Please try again.", "danger")
        return redirect(url_for("home"))


# ...............................................................


@app.route("/")
def home():
    logged_in = session.get("loggedin", False)
    username = session.get("username", "")

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM carrusel ORDER BY id DESC LIMIT 5")
        slides = cursor.fetchall()

        cursor.execute("SELECT * FROM contenido_pagina")
        contenido_rows = cursor.fetchall()
        cursor.close()

        contenido = {}
        for row in contenido_rows:
            contenido[row["seccion"]] = row

    except:
        slides = []
        contenido = {}

    return render_template(
        "index.html",
        logged_in=logged_in,
        username=username,
        slides=slides,
        contenido=contenido,
    )


# ...............................................................


@app.route("/register", methods=["POST"])
@limiter.limit("3 per minute")
def register():
    try:
        recaptcha_response = request.form.get("g-recaptcha-response")
        if not recaptcha_response or not verify_recaptcha(recaptcha_response):
            return jsonify(
                {
                    "success": False,
                    "message": "Please complete the CAPTCHA.",
                    "icon": "warning",
                }
            )

        first_name = request.form.get("name", "").strip()
        last_name = request.form.get("lastname", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm-password", "").strip()
        fecha_nacimiento = request.form.get("birthdate", "").strip()

        if not all(
            [
                first_name,
                last_name,
                username,
                email,
                password,
                confirm_password,
                fecha_nacimiento,
            ]
        ):
            return jsonify(
                {
                    "success": False,
                    "message": "All fields are required.",
                    "icon": "warning",
                }
            )

        if (
            len(first_name) > 50
            or len(last_name) > 50
            or len(username) > 25
            or len(email) > 100
        ):
            return jsonify(
                {
                    "success": False,
                    "message": "Character limit exceeded.",
                    "icon": "warning",
                }
            )

        if any(
            c in first_name or c in last_name or c in username or c in email
            for c in ["<", ">"]
        ):
            return jsonify(
                {
                    "success": False,
                    "message": "Invalid characters detected.",
                    "icon": "warning",
                }
            )

        try:
            birth_date = datetime.strptime(fecha_nacimiento, "%m/%d/%Y").date()
            fecha_nacimiento_mysql = birth_date.strftime("%Y-%m-%d")

            today = datetime.now().date()
            age = (
                today.year
                - birth_date.year
                - ((today.month, today.day) < (birth_date.month, birth_date.day))
            )

            if age < 13:
                return jsonify(
                    {
                        "success": False,
                        "message": "You must be at least 13 years old.",
                        "icon": "warning",
                    }
                )

            if age > 120:
                return jsonify(
                    {
                        "success": False,
                        "message": "Invalid birth date.",
                        "icon": "warning",
                    }
                )

            if birth_date > today:
                return jsonify(
                    {
                        "success": False,
                        "message": "Birth date cannot be in the future.",
                        "icon": "warning",
                    }
                )

        except ValueError as e:
            print(f"Date parsing error: {e}")
            return jsonify(
                {
                    "success": False,
                    "message": "Invalid date format. Use MM/DD/YYYY.",
                    "icon": "warning",
                }
            )

        if password != confirm_password:
            return jsonify(
                {
                    "success": False,
                    "message": "Passwords do not match.",
                    "icon": "warning",
                }
            )

        password_regex = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"
        if not re.search(password_regex, password):
            return jsonify(
                {
                    "success": False,
                    "message": "Password must be at least 8 characters with uppercase, lowercase, and number.",
                    "icon": "warning",
                }
            )

        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "SELECT * FROM usuarios WHERE nombre_usuario = %s OR correo = %s",
                (username, email),
            )
            account = cursor.fetchone()

            if account:
                cursor.close()
                return jsonify(
                    {
                        "success": False,
                        "message": "Username or email already exists.",
                        "icon": "warning",
                    }
                )

            hash_password = hashlib.sha256(password.encode()).hexdigest()

            cursor.execute(
                """
                INSERT INTO usuarios (nombre, apellido, nombre_usuario, correo, fecha_nacimiento, password, rol, tipo_registro) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
                (
                    first_name,
                    last_name,
                    username,
                    email,
                    fecha_nacimiento_mysql,
                    hash_password,
                    "usuario",
                    "normal",
                ),
            )

            mysql.connection.commit()
            cursor.close()

            print(f"✅ Usuario registrado exitosamente: {username}")
            return jsonify(
                {
                    "success": True,
                    "message": "Registration successful! You can now log in.",
                    "icon": "success",
                }
            )

        except MySQLdb.Error as db_error:
            mysql.connection.rollback()
            print(f"❌ Database error: {db_error}")
            return jsonify(
                {
                    "success": False,
                    "message": f"Database error: {str(db_error)}",
                    "icon": "error",
                }
            )

    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback

        traceback.print_exc()
        return jsonify(
            {"success": False, "message": f"Server error: {str(e)}", "icon": "error"}
        )


# ...............................................................


@app.route("/logout")
def logout():
    session.pop("loggedin", None)
    session.pop("username", None)
    session.pop("rol", None)
    session.pop("tipo_registro", None)
    session.pop("nombre_negocio", None)
    session.pop("cart", None)
    flash("Has cerrado sesión exitosamente.", "info")
    return redirect(url_for("home"))


# ...............................................................


@app.route("/dashboard")
def dashboard():
    if not session.get("loggedin"):
        return redirect(url_for("home"))

    if session.get("rol") != "admin":
        return redirect(url_for("home"))

    username = session.get("username", "")
    
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        cursor.execute(
            """
            SELECT 
                COUNT(*) as total_pedidos,
                SUM(CASE WHEN estado_pedido = 'pagado' THEN total ELSE 0 END) as ventas_totales,
                COUNT(CASE WHEN DATE(fecha_creacion) = CURDATE() THEN 1 END) as pedidos_hoy
            FROM pedidos
            """
        )
        stats = cursor.fetchone()
        
        cursor.execute("SELECT COUNT(*) as total FROM usuarios WHERE rol = 'usuario'")
        clientes = cursor.fetchone()
        
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE stock < 10")
        stock_bajo = cursor.fetchone()
        
        cursor.execute(
            """
            SELECT 
                p.id,
                p.total,
                p.estado_pedido,
                p.fecha_creacion,
                u.nombre as cliente_nombre,
                u.correo as cliente_email
            FROM pedidos p
            INNER JOIN usuarios u ON p.usuario_id = u.id_usuario
            ORDER BY p.fecha_creacion DESC
            LIMIT 5
            """
        )
        pedidos_recientes = cursor.fetchall()
        
        for pedido in pedidos_recientes:
            cursor.execute(
                """
                SELECT COALESCE(d.nombre, pr.nombre) as nombre_producto
                FROM detalle_pedidos d
                LEFT JOIN productos pr ON d.producto_id = pr.id
                WHERE d.pedido_id = %s
                LIMIT 1
                """,
                (pedido["id"],),
            )
            producto = cursor.fetchone()
            pedido["producto_principal"] = producto["nombre_producto"] if producto else "N/A"
        
        cursor.close()
        
        return render_template(
            "dashboard.html",
            username=username,
            stats=stats,
            clientes=clientes,
            stock_bajo=stock_bajo,
            pedidos_recientes=pedidos_recientes,
        )
        
    except Exception as e:
        print(f"Error cargando dashboard: {e}")
        import traceback
        traceback.print_exc()
        return render_template("dashboard.html", username=username)


# ...............................................................


@app.route("/seller/dashboard")
@seller_required
def seller_dashboard():
    if session.get("rol") != "vendedor":
        return redirect(url_for("dashboard"))  # Admin goes to main dashboard

    username = session.get("username", "")
    nombre_negocio = session.get("nombre_negocio", "")

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (username,)
        )
        user = cursor.fetchone()

        if user:
            user_id = user["id_usuario"]

            cursor.execute(
                "SELECT COUNT(*) as count FROM productos WHERE usuario_id = %s",
                (user_id,),
            )
            result = cursor.fetchone()
            productos_count = result["count"] if result else 0
            
            cursor.execute(
                """
                SELECT 
                    COUNT(DISTINCT ped.id) as total_ventas,
                    SUM(dp.subtotal) as ingresos_totales,
                    COUNT(DISTINCT CASE WHEN ped.estado_pedido = 'pagado' THEN ped.id END) as ventas_pagadas
                FROM pedidos ped
                INNER JOIN detalle_pedidos dp ON ped.id = dp.pedido_id
                INNER JOIN productos p ON dp.producto_id = p.id
                WHERE p.usuario_id = %s
                """,
                (user_id,),
            )
            ventas_stats = cursor.fetchone()
            
            cursor.execute(
                "SELECT COUNT(*) as total FROM productos WHERE usuario_id = %s AND stock < 10",
                (user_id,),
            )
            stock_bajo = cursor.fetchone()
            
            cursor.execute(
                """
                SELECT DISTINCT
                    ped.id,
                    ped.total,
                    ped.estado_pedido,
                    ped.fecha_creacion,
                    u.nombre as cliente_nombre
                FROM pedidos ped
                INNER JOIN detalle_pedidos dp ON ped.id = dp.pedido_id
                INNER JOIN productos p ON dp.producto_id = p.id
                INNER JOIN usuarios u ON ped.usuario_id = u.id_usuario
                WHERE p.usuario_id = %s
                ORDER BY ped.fecha_creacion DESC
                LIMIT 5
                """,
                (user_id,),
            )
            ventas_recientes = cursor.fetchall()
            
            for venta in ventas_recientes:
                cursor.execute(
                    """
                    SELECT SUM(dp.subtotal) as total_vendedor
                    FROM detalle_pedidos dp
                    INNER JOIN productos p ON dp.producto_id = p.id
                    WHERE dp.pedido_id = %s AND p.usuario_id = %s
                    """,
                    (venta["id"], user_id),
                )
                total_result = cursor.fetchone()
                venta["total_vendedor"] = total_result["total_vendedor"] if total_result else 0
        else:
            productos_count = 0
            ventas_stats = None
            stock_bajo = None
            ventas_recientes = []

        cursor.close()
    except Exception as e:
        print(f"Error in seller dashboard: {e}")
        import traceback
        traceback.print_exc()
        productos_count = 0
        ventas_stats = None
        stock_bajo = None
        ventas_recientes = []

    return render_template(
        "seller/dashboard.html",
        username=username,
        nombre_negocio=nombre_negocio,
        productos_count=productos_count,
        ventas_stats=ventas_stats,
        stock_bajo=stock_bajo,
        ventas_recientes=ventas_recientes,
    )


@app.route("/seller/setup", methods=["GET", "POST"])
def seller_setup():
    if not session.get("loggedin") or session.get("rol") != "vendedor":
        return redirect(url_for("home"))

    if request.method == "POST":
        business_name = request.form.get("business_name", "").strip()

        if not business_name:
            flash("Business name is required.", "warning")
            return redirect(url_for("seller_setup"))

        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "UPDATE usuarios SET nombre_negocio = %s, vendedor_verificado = 1 WHERE nombre_usuario = %s",
                (business_name, session.get("username")),
            )
            mysql.connection.commit()
            cursor.close()

            session["nombre_negocio"] = business_name
            flash("Setup completed! Welcome to your dashboard.", "success")
            return redirect(url_for("seller_dashboard"))

        except Exception as e:
            print(f"Error in seller setup: {e}")
            flash("An error occurred.", "danger")
            return redirect(url_for("seller_setup"))

    return render_template("seller/setup.html")


# ...............................................................


@app.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    try:
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            return jsonify(
                {
                    "success": False,
                    "message": "Please enter username and password.",
                    "icon": "warning",
                }
            )

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM usuarios WHERE nombre_usuario = %s", (username,))
        account = cursor.fetchone()

        if account:
            if account.get("tipo_registro") == "google":
                cursor.close()
                return jsonify(
                    {
                        "success": False,
                        "message": 'You registered with Google. Please use "Sign in with Google".',
                        "icon": "warning",
                    }
                )

            if account["password"] == hashlib.sha256(password.encode()).hexdigest():
                if account["estado"] == "active":
                    session["loggedin"] = True
                    session["username"] = account["nombre_usuario"]
                    session["rol"] = account["rol"]
                    session["tipo_registro"] = account.get("tipo_registro", "normal")

                    cursor.close()

                    if account["rol"] == "admin":
                        redirect_url = "/dashboard"
                    elif account["rol"] == "vendedor":
                        # Check if business name is set
                        if account.get("nombre_negocio"):
                            session["nombre_negocio"] = account["nombre_negocio"]
                            redirect_url = "/seller/dashboard"
                        else:
                            redirect_url = "/seller/setup"
                    else:
                        redirect_url = "/"

                    return jsonify(
                        {
                            "success": True,
                            "message": "Login successful!",
                            "icon": "success",
                            "redirect": redirect_url,
                        }
                    )

                elif account["estado"] == "suspended":
                    cursor.close()
                    return jsonify(
                        {
                            "success": False,
                            "message": "Your account has been suspended. Contact the administrator.",
                            "icon": "warning",
                        }
                    )
            else:
                cursor.close()
                return jsonify(
                    {
                        "success": False,
                        "message": "Incorrect username or password.",
                        "icon": "error",
                    }
                )
        else:
            cursor.close()
            return jsonify(
                {
                    "success": False,
                    "message": "Incorrect username or password.",
                    "icon": "error",
                }
            )

    except Exception as e:
        print(f"❌ Login error: {e}")
        import traceback

        traceback.print_exc()
        return jsonify(
            {
                "success": False,
                "message": f"An error occurred: {str(e)}",
                "icon": "error",
            }
        )


# ...............................................................


@app.route("/carousel", methods=["GET", "POST"])
@admin_required
def carousel():
    msg = ""
    icon_type = "error"
    admin_name = session.get("username")

    if request.method == "POST":
        try:
            titulo = request.form.get("titulo", "").strip()
            subtitulo = request.form.get("subtitulo", "").strip()
            file = request.files.get("slide-image")

            if not titulo or not subtitulo:
                raise Exception("Título y subtítulo son requeridos.")

            if len(titulo) > 100:
                raise Exception("Título muy largo (máx 100 caracteres).")

            if len(subtitulo) > 200:
                raise Exception("Subtítulo muy largo (máx 200 caracteres).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,()\-!]+$")
            if not regex_text.match(titulo):
                raise Exception("El título contiene caracteres inválidos.")

            if not regex_text.match(subtitulo):
                raise Exception("El subtítulo contiene caracteres inválidos.")

            if not file or file.filename == "":
                raise Exception("Por favor selecciona una imagen.")

            imagen_url_db = save_image_secure(file, folder="carousel")

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "INSERT INTO carrusel (titulo, subtitulo, imagen_url) VALUES (%s, %s, %s)",
                (titulo, subtitulo, imagen_url_db),
            )
            mysql.connection.commit()
            cursor.close()

            msg = "¡Slide agregado exitosamente!"
            icon_type = "success"

        except Exception as e:
            try:
                mysql.connection.rollback()
            except:
                pass
            msg = str(e)
            icon_type = "error"

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel ORDER BY id DESC")
    carrusel = cursor.fetchall()
    cursor.close()

    return render_template(
        "carousel.html",
        msg=msg,
        icon_type=icon_type,
        username=admin_name,
        carrusel=carrusel,
    )


# ...............................................................


@app.route("/edit_slide/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_slide(id):
    msg = ""
    icon_type = "error"
    admin_name = session.get("username")

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel WHERE id = %s", (id,))
    slide = cursor.fetchone()
    cursor.close()

    if not slide:
        flash("Slide no encontrado.", "danger")
        return redirect(url_for("carousel"))

    if request.method == "POST":
        try:
            titulo = request.form.get("titulo", "").strip()
            subtitulo = request.form.get("subtitulo", "").strip()
            file = request.files.get("slide-image")

            if not titulo or not subtitulo:
                raise Exception("Título y subtítulo son requeridos.")

            if len(titulo) > 100:
                raise Exception("Título muy largo (máx 100 caracteres).")

            if len(subtitulo) > 200:
                raise Exception("Subtítulo muy largo (máx 200 caracteres).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,()\-!]+$")
            if not regex_text.match(titulo):
                raise Exception("El título contiene caracteres inválidos.")

            if not regex_text.match(subtitulo):
                raise Exception("El subtítulo contiene caracteres inválidos.")

            imagen_url_db = slide["imagen_url"]

            if file and file.filename:
                new_relative_path = save_image_secure(file, folder="carousel")

                try:
                    if imagen_url_db:
                        old_path = os.path.join(app.root_path, "static", imagen_url_db)
                        if os.path.exists(old_path):
                            os.remove(old_path)
                except Exception:
                    pass

                imagen_url_db = new_relative_path

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "UPDATE carrusel SET titulo = %s, subtitulo = %s, imagen_url = %s WHERE id = %s",
                (titulo, subtitulo, imagen_url_db, id),
            )
            mysql.connection.commit()
            cursor.close()

            msg = "¡Slide actualizado exitosamente!"
            icon_type = "success"

        except Exception as e:
            try:
                mysql.connection.rollback()
            except:
                pass
            msg = str(e)
            icon_type = "error"

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT * FROM carrusel WHERE id = %s", (id,))
            slide = cursor.fetchone()
            cursor.close()

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel ORDER BY id DESC")
    carrusel = cursor.fetchall()
    cursor.close()

    return render_template(
        "carousel.html",
        msg=msg,
        icon_type=icon_type,
        username=admin_name,
        slide=slide,
        carrusel=carrusel,
    )


# ...............................................................


@app.route("/carousel/delete/<int:id>", methods=["GET"])
@admin_required
def delete_slide(id):
    msg = ""
    icon_type = "error"
    admin_name = session.get("username")

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT imagen_url FROM carrusel WHERE id = %s", (id,))
        slide = cursor.fetchone()

        if slide:
            image_path = os.path.join(app.root_path, "static", slide["imagen_url"])
            if os.path.exists(image_path):
                os.remove(image_path)

            cursor.execute("DELETE FROM carrusel WHERE id = %s", (id,))
            mysql.connection.commit()
            msg = "Slide eliminado exitosamente."
            icon_type = "success"
        else:
            msg = "Slide no encontrado."

        cursor.close()

    except Exception as e:
        mysql.connection.rollback()
        msg = str(e)
        icon_type = "error"

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM carrusel ORDER BY id DESC")
    carrusel = cursor.fetchall()
    cursor.close()

    return render_template(
        "carousel.html",
        msg=msg,
        icon_type=icon_type,
        username=admin_name,
        carrusel=carrusel,
    )


# ...............................................................


@app.route("/contenido", methods=["GET", "POST"])
@admin_required
def contenido():
    msg = ""
    icon_type = "error"
    admin_name = session.get("username")

    if request.method == "POST":
        try:
            seccion = request.form.get("seccion", "").strip()
            titulo = request.form.get("titulo", "").strip()
            subtitulo = request.form.get("subtitulo", "").strip()
            descripcion = request.form.get("descripcion", "").strip()

            if not seccion:
                raise Exception("La sección es requerida.")

            if titulo and len(titulo) > 500:
                raise Exception("Título muy largo (máx 500 caracteres).")

            if subtitulo and len(subtitulo) > 500:
                raise Exception("Subtítulo muy largo (máx 500 caracteres).")

            if descripcion and len(descripcion) > 1000:
                raise Exception("Descripción muy larga (máx 1000 caracteres).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,()\-!¿?&]+$")

            if titulo and not regex_text.match(titulo):
                raise Exception("El título contiene caracteres inválidos.")

            if subtitulo and not regex_text.match(subtitulo):
                raise Exception("El subtítulo contiene caracteres inválidos.")

            if descripcion and not regex_text.match(descripcion):
                raise Exception("La descripción contiene caracteres inválidos.")

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

            cursor.execute(
                "SELECT id FROM contenido_pagina WHERE seccion = %s", (seccion,)
            )
            existe = cursor.fetchone()

            if existe:
                cursor.execute(
                    """
                    UPDATE contenido_pagina 
                    SET titulo = %s, subtitulo = %s, descripcion = %s 
                    WHERE seccion = %s
                """,
                    (titulo, subtitulo, descripcion, seccion),
                )
                msg = "¡Contenido actualizado exitosamente!"
            else:
                cursor.execute(
                    """
                    INSERT INTO contenido_pagina (seccion, titulo, subtitulo, descripcion) 
                    VALUES (%s, %s, %s, %s)
                """,
                    (seccion, titulo, subtitulo, descripcion),
                )
                msg = "¡Contenido agregado exitosamente!"

            mysql.connection.commit()
            cursor.close()
            icon_type = "success"

        except Exception as e:
            try:
                mysql.connection.rollback()
            except:
                pass
            msg = str(e)
            icon_type = "error"

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM contenido_pagina ORDER BY seccion")
    contenidos = cursor.fetchall()
    cursor.close()

    return render_template(
        "contenido.html",
        msg=msg,
        icon_type=icon_type,
        username=admin_name,
        contenidos=contenidos,
    )


# ...............................................................


@app.route("/contenido/edit/<seccion>", methods=["GET"])
@admin_required
def edit_contenido(seccion):
    admin_name = session.get("username")

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM contenido_pagina WHERE seccion = %s", (seccion,))
    contenido = cursor.fetchone()

    cursor.execute("SELECT * FROM contenido_pagina ORDER BY seccion")
    contenidos = cursor.fetchall()
    cursor.close()

    return render_template(
        "contenido.html",
        username=admin_name,
        contenido=contenido,
        contenidos=contenidos,
    )


# ...............................................................


@app.route("/coleccion")
def coleccion():
    logged_in = session.get("loggedin", False)
    username = session.get("username", "")

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        cursor.execute(
            """
            SELECT m.*, COUNT(p.id) as productos_count 
            FROM marcas m 
            LEFT JOIN productos p ON m.id = p.marca_id 
            GROUP BY m.id 
            ORDER BY m.nombre
        """
        )
        marcas = cursor.fetchall()

        cursor.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cursor.fetchall()

        cursor.close()

    except Exception as e:
        print(f"Error cargando colección: {e}")
        marcas = []
        categorias = []

    return render_template(
        "coleccion.html",
        logged_in=logged_in,
        username=username,
        marcas=marcas,
        categorias=categorias,
    )


# ...............................................................


@app.route("/coleccion/marca/<int:marca_id>")
def marca_productos(marca_id):
    logged_in = session.get("loggedin", False)
    username = session.get("username", "")

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        cursor.execute("SELECT * FROM marcas WHERE id = %s", (marca_id,))
        marca = cursor.fetchone()

        if not marca:
            cursor.close()
            flash("Marca no encontrada.", "warning")
            return redirect(url_for("coleccion"))

        cursor.execute(
            """
            SELECT p.*, m.nombre as marca_nombre, u.nombre_negocio
            FROM productos p 
            LEFT JOIN marcas m ON p.marca_id = m.id 
            LEFT JOIN usuarios u ON p.usuario_id = u.id_usuario
            WHERE p.marca_id = %s 
            ORDER BY p.id DESC
        """,
            (marca_id,),
        )
        productos = cursor.fetchall()

        cursor.close()

    except Exception as e:
        print(f"Error cargando productos de marca: {e}")
        flash("Error al cargar los productos.", "danger")
        return redirect(url_for("coleccion"))

    return render_template(
        "marca.html",
        logged_in=logged_in,
        username=username,
        marca=marca,
        productos=productos,
    )


# ...............................................................


@app.route("/checkout")
@login_required
def checkout():
    logged_in = session.get("loggedin", False)
    username = session.get("username", "")

    return render_template("checkout.html", logged_in=logged_in, username=username)


# ...............................................................


@app.route("/api/productos")
def api_productos():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            """
            SELECT p.*, m.nombre as marca_nombre, c.nombre as categoria_nombre, u.nombre_negocio
            FROM productos p
            LEFT JOIN marcas m ON p.marca_id = m.id
            LEFT JOIN categorias c ON p.categoria_id = c.id
            LEFT JOIN usuarios u ON p.usuario_id = u.id_usuario
            WHERE p.estado = 'active'
            ORDER BY p.id DESC
        """
        )
        productos = cursor.fetchall()
        cursor.close()

        return jsonify(productos)
    except Exception as e:
        print(f"Error en API productos: {e}")
        return jsonify([])


# ...............................................................


@app.route("/api/productos/nuevos")
def api_productos_nuevos():
    """Obtiene los productos más recientes (últimos 8)"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            """
            SELECT p.*, m.nombre as marca_nombre, c.nombre as categoria_nombre, u.nombre_negocio
            FROM productos p
            LEFT JOIN marcas m ON p.marca_id = m.id
            LEFT JOIN categorias c ON p.categoria_id = c.id
            LEFT JOIN usuarios u ON p.usuario_id = u.id_usuario
            WHERE p.estado = 'active'
            ORDER BY p.fecha_creacion DESC
            LIMIT 8
        """
        )
        productos = cursor.fetchall()
        cursor.close()

        return jsonify(productos)
    except Exception as e:
        print(f"Error en API productos nuevos: {e}")
        return jsonify([])


# ...............................................................


# ...............................................................


@app.route("/productos", methods=["GET", "POST"])
@seller_required
def productos():
    msg = ""
    icon_type = "error"
    admin_name = session.get("username")
    rol = session.get("rol")

    # Get user ID for seller
    user_id = None
    if rol == "vendedor":
        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
                (admin_name,),
            )
            user = cursor.fetchone()
            if user:
                user_id = user["id_usuario"]
            cursor.close()
        except:
            pass

    if request.method == "POST":
        try:
            nombre_producto = request.form.get("product-name", "").strip()
            descripcion = request.form.get("product-description", "").strip()
            precio_raw = request.form.get("precio", "").strip()
            stock_raw = request.form.get("stock", "").strip()
            marca_id = request.form.get("marca", "").strip()
            categoria_id = request.form.get("categoria", "").strip()
            estado = request.form.get("estado", "active").strip()

            # Validaciones
            if (
                not nombre_producto
                or precio_raw == ""
                or stock_raw == ""
                or not marca_id
                or not categoria_id
            ):
                raise Exception("All fields marked with (*) are required.")

            if len(nombre_producto) > 100:
                raise Exception("Product name too long (max 100 characters).")
            if len(descripcion) > 500:
                raise Exception("Description too long (max 500 characters).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s.,()\'\-!]+$")
            if not regex_text.match(nombre_producto):
                raise Exception("Product name contains invalid characters.")
            if descripcion and not regex_text.match(descripcion):
                raise Exception("Description contains invalid characters.")

            # Validar precio
            try:
                precio_valor = float(precio_raw)
            except ValueError:
                raise Exception("Price must be a numeric value.")
            if (
                precio_valor < 0
                or precio_valor == float("inf")
                or precio_valor != precio_valor
            ):
                raise Exception("Invalid price value.")
            if precio_valor > 10000:
                raise Exception("Price cannot exceed $10,000.")

            # Validar stock
            try:
                stock_valor = int(stock_raw)
            except ValueError:
                raise Exception("Stock must be an integer value.")
            if stock_valor < 0:
                raise Exception("Stock cannot be negative.")

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT id FROM marcas WHERE id = %s", (marca_id,))
            if not cursor.fetchone():
                raise Exception("Invalid brand selected.")

            cursor.execute("SELECT id FROM categorias WHERE id = %s", (categoria_id,))
            if not cursor.fetchone():
                raise Exception("Invalid category selected.")

            if estado not in ["active", "inactive"]:
                raise Exception("Invalid status selected.")

            imagen_url_db = None
            if "product-image" in request.files:
                file = request.files["product-image"]
                if file and file.filename:
                    imagen_url_db = save_image_secure(file, folder="productos")

            sql = """INSERT INTO productos (nombre, descripcion, precio, marca_id, categoria_id, imagen_url, stock, estado, fecha_creacion, usuario_id)  VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), %s)"""
            cursor.execute(
                sql,
                (
                    nombre_producto,
                    descripcion,
                    precio_valor,
                    marca_id,
                    categoria_id,
                    imagen_url_db,
                    stock_valor,
                    estado,
                    user_id,
                ),
            )
            mysql.connection.commit()
            cursor.close()

            msg = "Product added successfully!"
            icon_type = "success"

        except Exception as e:
            try:
                mysql.connection.rollback()
            except Exception:
                pass
            msg = str(e)
            icon_type = "error"

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if rol == "vendedor" and user_id:
        cursor.execute(
            """
            SELECT p.*, m.nombre as marca_nombre, c.nombre as categoria_nombre 
            FROM productos p 
            LEFT JOIN marcas m ON p.marca_id = m.id 
            LEFT JOIN categorias c ON p.categoria_id = c.id 
            WHERE p.usuario_id = %s
            ORDER BY p.fecha_creacion DESC
        """,
            (user_id,),
        )
    else:
        cursor.execute(
            """
            SELECT p.*, m.nombre as marca_nombre, c.nombre as categoria_nombre, u.nombre_negocio
            FROM productos p 
            LEFT JOIN marcas m ON p.marca_id = m.id 
            LEFT JOIN categorias c ON p.categoria_id = c.id 
            LEFT JOIN usuarios u ON p.usuario_id = u.id_usuario
            ORDER BY p.fecha_creacion DESC
        """
        )

    productos_list = cursor.fetchall()

    cursor.execute("SELECT * FROM marcas ORDER BY nombre")
    marcas = cursor.fetchall()

    cursor.execute("SELECT * FROM categorias ORDER BY nombre")
    categorias = cursor.fetchall()

    cursor.close()

    return render_template(
        "productos.html",
        msg=msg,
        icon_type=icon_type,
        username=admin_name,
        productos=productos_list,
        marcas=marcas,
        categorias=categorias,
    )


# ...............................................................


@app.route("/productos/editar/<int:id_producto>", methods=["GET", "POST"])
@seller_required
def editar_producto(id_producto):
    admin_name = session.get("username")
    rol = session.get("rol")

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM productos WHERE id = %s", (id_producto,))
    producto = cursor.fetchone()

    if not producto:
        cursor.close()
        flash("Product not found.", "danger")
        return redirect(url_for("productos"))

    if rol == "vendedor":
        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (admin_name,)
        )
        user = cursor.fetchone()
        if user and producto.get("usuario_id") != user["id_usuario"]:
            cursor.close()
            flash("You don't have permission to edit this product.", "danger")
            return redirect(url_for("productos"))

    cursor.close()

    if request.method == "POST":
        try:
            nombre = request.form.get("product-name", "").strip()
            descripcion = request.form.get("product-description", "").strip()
            precio_raw = request.form.get("precio", "").strip()
            stock_raw = request.form.get("stock", "").strip()
            marca_id = request.form.get("marca", "").strip()
            categoria_id = request.form.get("categoria", "").strip()
            estado = request.form.get("estado", "active").strip()

            # Validaciones
            if (
                not nombre
                or precio_raw == ""
                or stock_raw == ""
                or not marca_id
                or not categoria_id
            ):
                raise Exception("All fields marked with (*) are required.")

            if len(nombre) > 100:
                raise Exception("Product name too long (max 100 characters).")
            if len(descripcion) > 500:
                raise Exception("Description too long (max 500 characters).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s.,()\'\-!]+$")
            if not regex_text.match(nombre):
                raise Exception("Product name contains invalid characters.")
            if descripcion and not regex_text.match(descripcion):
                raise Exception("Description contains invalid characters.")

            # Validar precio
            try:
                precio_valor = float(precio_raw)
            except ValueError:
                raise Exception("Price must be a numeric value.")
            if (
                precio_valor < 0
                or precio_valor == float("inf")
                or precio_valor != precio_valor
            ):
                raise Exception("Invalid price value.")
            if precio_valor > 10000:
                raise Exception("Price cannot exceed $10,000.")

            # Validar stock
            try:
                stock_valor = int(stock_raw)
            except ValueError:
                raise Exception("Stock must be an integer value.")
            if stock_valor < 0:
                raise Exception("Stock cannot be negative.")

            # Validar marca y categoría
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT id FROM marcas WHERE id = %s", (marca_id,))
            if not cursor.fetchone():
                raise Exception("Invalid brand selected.")

            cursor.execute("SELECT id FROM categorias WHERE id = %s", (categoria_id,))
            if not cursor.fetchone():
                raise Exception("Invalid category selected.")

            # Validar estado
            if estado not in ["active", "inactive"]:
                raise Exception("Invalid status selected.")

            # Manejar imagen
            imagen_url_db = producto.get("imagen_url")

            if "product-image" in request.files:
                file = request.files["product-image"]
                if file and file.filename:
                    new_relative_path = save_image_secure(file, folder="productos")

                    # Eliminar imagen anterior
                    try:
                        if imagen_url_db:
                            old_path = os.path.join(
                                app.root_path, "static", imagen_url_db
                            )
                            if os.path.exists(old_path):
                                os.remove(old_path)
                    except Exception:
                        pass

                    imagen_url_db = new_relative_path

            # Actualizar producto
            sql = """
                UPDATE productos SET 
                    nombre = %s,
                    descripcion = %s,
                    precio = %s,
                    marca_id = %s,
                    categoria_id = %s,
                    imagen_url = %s,
                    stock = %s,
                    estado = %s
                WHERE id = %s
            """
            cursor.execute(
                sql,
                (
                    nombre,
                    descripcion,
                    precio_valor,
                    marca_id,
                    categoria_id,
                    imagen_url_db,
                    stock_valor,
                    estado,
                    id_producto,
                ),
            )
            mysql.connection.commit()
            cursor.close()

            flash("Product successfully updated!", "success")
            return redirect(url_for("productos"))

        except Exception as e:
            try:
                mysql.connection.rollback()
            except Exception:
                pass

            msg = f"Error updating the product: {str(e)}"
            icon_type = "error"

            cursor_error = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor_error.execute(
                "SELECT * FROM productos WHERE id = %s", (id_producto,)
            )
            producto_error = cursor_error.fetchone()

            cursor_error.execute("SELECT * FROM marcas ORDER BY nombre")
            marcas = cursor_error.fetchall()

            cursor_error.execute("SELECT * FROM categorias ORDER BY nombre")
            categorias = cursor_error.fetchall()

            cursor_error.execute(
                """
                SELECT p.*, m.nombre as marca_nombre, c.nombre as categoria_nombre 
                FROM productos p 
                LEFT JOIN marcas m ON p.marca_id = m.id 
                LEFT JOIN categorias c ON p.categoria_id = c.id 
                ORDER BY p.fecha_creacion DESC
            """
            )
            productos_list = cursor_error.fetchall()

            cursor_error.close()

            return render_template(
                "productos.html",
                username=admin_name,
                producto=producto_error,
                msg=msg,
                icon_type=icon_type,
                marcas=marcas,
                categorias=categorias,
                productos=productos_list,
            )

    # GET request - cargar datos para editar
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM marcas ORDER BY nombre")
    marcas = cursor.fetchall()

    cursor.execute("SELECT * FROM categorias ORDER BY nombre")
    categorias = cursor.fetchall()

    cursor.execute(
        """
        SELECT p.*, m.nombre as marca_nombre, c.nombre as categoria_nombre 
        FROM productos p 
        LEFT JOIN marcas m ON p.marca_id = m.id 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        ORDER BY p.fecha_creacion DESC
    """
    )
    productos_list = cursor.fetchall()

    cursor.close()

    return render_template(
        "productos.html",
        username=admin_name,
        producto=producto,
        msg="",
        icon_type="",
        marcas=marcas,
        categorias=categorias,
        productos=productos_list,
    )


# ...............................................................


@app.route("/productos/eliminar/<int:id_producto>")
@seller_required
def eliminar_producto(id_producto):
    try:
        rol = session.get("rol")
        username = session.get("username")

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM productos WHERE id = %s", (id_producto,))
        producto = cursor.fetchone()

        if producto:
            # Verificar permisos: vendedor solo puede eliminar sus propios productos
            if rol == "vendedor":
                cursor.execute(
                    "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
                    (username,),
                )
                user = cursor.fetchone()
                if user and producto.get("usuario_id") != user["id_usuario"]:
                    cursor.close()
                    flash("You don't have permission to delete this product.", "danger")
                    return redirect(url_for("productos"))
            # Eliminar imagen del filesystem
            if producto["imagen_url"]:
                image_path = os.path.join(
                    app.root_path, "static", producto["imagen_url"]
                )
                if os.path.exists(image_path):
                    os.remove(image_path)

            # Eliminar producto de la DB
            cursor.execute("DELETE FROM productos WHERE id = %s", (id_producto,))
            mysql.connection.commit()
            flash("Product successfully deleted!", "success")
        else:
            flash("Product not found.", "warning")

        cursor.close()

    except Exception as e:
        mysql.connection.rollback()
        flash(f"Error deleting product: {str(e)}", "danger")

    return redirect(url_for("productos"))


# ...............................................................


@app.route("/api/checkout", methods=["POST"])
@limiter.limit("10 per minute")
def api_checkout():
    try:
        data = request.get_json()

        # Validar datos requeridos
        required_fields = [
            "nombre",
            "apellido",
            "email",
            "telefono",
            "direccion",
            "ciudad",
            "estado",
            "codigo_postal",
            "pais",
            "items",
            "total",
        ]

        for field in required_fields:
            if field not in data or not data[field]:
                return (
                    jsonify({"success": False, "message": f"Campo requerido: {field}"}),
                    400,
                )

        items = data["items"]
        if not items or len(items) == 0:
            return jsonify({"success": False, "message": "El carrito está vacío"}), 400

        # Obtener usuario_id si está logueado
        usuario_id = None
        if session.get("loggedin"):
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
                (session.get("username"),),
            )
            user = cursor.fetchone()
            if user:
                usuario_id = user["id_usuario"]
            cursor.close()

        # Insertar pedido
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            """
            INSERT INTO pedidos (
                usuario_id, nombre_contacto, apellido_contacto, email_contacto, 
                telefono_contacto, direccion_envio, ciudad, estado_envio, 
                codigo_postal, pais, total, metodo_pago, estado_pedido
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
            (
                usuario_id,
                data["nombre"],
                data["apellido"],
                data["email"],
                data["telefono"],
                data["direccion"],
                data["ciudad"],
                data["estado"],
                data["codigo_postal"],
                data["pais"],
                data["total"],
                "paypal",
                "pendiente",
            ),
        )

        pedido_id = cursor.lastrowid

        # Insertar detalles del pedido
        for item in items:
            cursor.execute(
                """
                INSERT INTO detalle_pedidos (pedido_id, producto_id, cantidad, precio_unitario, subtotal)
                VALUES (%s, %s, %s, %s, %s)
            """,
                (
                    pedido_id,
                    item["id"],
                    item["quantity"],
                    item["precio"],
                    item["precio"] * item["quantity"],
                ),
            )

        mysql.connection.commit()
        cursor.close()

        return jsonify(
            {
                "success": True,
                "message": "Pedido creado exitosamente",
                "pedido_id": pedido_id,
            }
        )

    except Exception as e:
        print(f"Error en checkout: {e}")
        import traceback

        traceback.print_exc()
        try:
            mysql.connection.rollback()
        except:
            pass
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500


# ...............................................................


@app.route("/add_to_cart", methods=["POST"])
@limiter.limit("30 per minute")
def add_to_cart():
    if "username" not in session:
        return (
            jsonify({"success": False, "message": "Please log in to add products."}),
            401,
        )

    try:
        data = request.get_json()
        product_id = str(data.get("product_id"))
        quantity = int(data.get("quantity", 1))

        if not product_id or not quantity:
            raise ValueError("Missing data")

        if quantity <= 0 or quantity > 20:
            raise ValueError("Invalid quantity")

    except Exception as e:
        print(f"Error processing JSON: {e}")
        return (
            jsonify({"success": False, "message": "Error in the received data."}),
            400,
        )

    # Inicializar carrito en session si no existe
    if "cart" not in session:
        session["cart"] = {}

    # Agregar o actualizar cantidad
    if product_id in session["cart"]:
        new_quantity = session["cart"][product_id] + quantity
        if new_quantity > 20:
            session["cart"][product_id] = 20
        else:
            session["cart"][product_id] = new_quantity
    else:
        session["cart"][product_id] = quantity

    session.modified = True

    total_items_in_cart = sum(session["cart"].values())

    return jsonify(
        {
            "success": True,
            "message": "Product added to cart!",
            "total_items": total_items_in_cart,
        }
    )


# ...............................................................


@app.route("/remove_from_cart", methods=["POST"])
@login_required
def remove_from_cart():
    try:
        data = request.get_json()
        product_id = str(data.get("product_id"))

        if not product_id:
            return jsonify({"success": False, "message": "Missing product_id"}), 400

        if "cart" not in session:
            return jsonify({"success": False, "message": "Cart is empty"}), 404

        if product_id in session["cart"]:
            del session["cart"][product_id]
            session.modified = True

            total_items = sum(session["cart"].values())

            return jsonify(
                {
                    "success": True,
                    "message": "Product removed from cart.",
                    "cart_count": total_items,
                }
            )
        else:
            return (
                jsonify({"success": False, "message": "Item not found in cart."}),
                404,
            )

    except Exception as e:
        print(f"[ERROR] Error removing from cart: {e}")
        import traceback

        traceback.print_exc()
        return (
            jsonify({"success": False, "message": f"An error occurred: {str(e)}"}),
            500,
        )


# ...............................................................


@app.route("/get_cart", methods=["GET"])
@login_required
def get_cart():
    try:
        cart_items = []
        totals = {"subtotal": 0.0, "total": 0.0}

        if "cart" in session and session["cart"]:
            product_ids = tuple(session["cart"].keys())

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            placeholders = ",".join(["%s"] * len(product_ids))
            sql = f"SELECT id, nombre, precio, imagen_url FROM productos WHERE id IN ({placeholders})"
            cursor.execute(sql, product_ids)
            productos_data = cursor.fetchall()
            cursor.close()

            productos_dict = {str(p["id"]): p for p in productos_data}

            subtotal = 0.0
            for product_id, quantity in session["cart"].items():
                if product_id in productos_dict:
                    producto = productos_dict[product_id]
                    precio_producto = float(producto["precio"])
                    item_total = precio_producto * quantity

                    cart_items.append(
                        {
                            "id": product_id,
                            "nombre": producto["nombre"],
                            "precio": precio_producto,
                            "imagen_url": producto["imagen_url"],
                            "quantity": quantity,
                            "item_total": item_total,
                        }
                    )
                    subtotal += item_total

            totals["subtotal"] = round(subtotal, 2)
            totals["total"] = round(subtotal, 2)

        return jsonify({"success": True, "cart_items": cart_items, "totals": totals})

    except Exception as e:
        print(f"Error al obtener el carrito: {e}")
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500


# ...............................................................


@app.route("/contacto", methods=["GET", "POST"])
@login_required
@limiter.limit("5 per hour", methods=["POST"])
def contacto():
    logged_in = session.get("loggedin", False)
    username = session.get("username", "")
    msg = ""
    icon_type = "error"

    # Obtener pedidos del usuario para contactar vendedores
    pedidos_usuario = []
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (username,)
        )
        user = cursor.fetchone()

        if user:
            user_id = user["id_usuario"]
            # Obtener pedidos con información del vendedor
            cursor.execute(
                """
                SELECT DISTINCT 
                    ped.id as pedido_id,
                    ped.fecha_creacion,
                    u.id_usuario as vendedor_id,
                    u.nombre_negocio,
                    u.nombre as vendedor_nombre
                FROM pedidos ped
                INNER JOIN detalle_pedidos dp ON ped.id = dp.pedido_id
                INNER JOIN productos p ON dp.producto_id = p.id
                INNER JOIN usuarios u ON p.usuario_id = u.id_usuario
                WHERE ped.usuario_id = %s AND u.rol = 'vendedor'
                ORDER BY ped.fecha_creacion DESC
            """,
                (user_id,),
            )
            pedidos_usuario = cursor.fetchall()
        cursor.close()
    except Exception as e:
        print(f"Error obteniendo pedidos: {e}")

    if request.method == "POST":
        try:
            tipo_contacto = request.form.get("tipo_contacto", "admin").strip()
            nombre = request.form.get("nombre", "").strip()
            email = request.form.get("email", "").strip()
            asunto = request.form.get("asunto", "").strip()
            mensaje = request.form.get("mensaje", "").strip()
            pedido_id = request.form.get("pedido_id", "").strip()
            vendedor_id = request.form.get("vendedor_id", "").strip()

            # Validaciones
            if not nombre or not email or not asunto or not mensaje:
                raise Exception("Todos los campos son requeridos.")

            if len(nombre) > 100:
                raise Exception("Nombre muy largo (máx 100 caracteres).")

            if len(email) > 150:
                raise Exception("Email muy largo (máx 150 caracteres).")

            if len(asunto) > 200:
                raise Exception("Asunto muy largo (máx 200 caracteres).")

            if len(mensaje) > 1000:
                raise Exception("Mensaje muy largo (máx 1000 caracteres).")

            regex_text = re.compile(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s.,'!()\-¿?]+$")
            if not regex_text.match(nombre):
                raise Exception("El nombre contiene caracteres inválidos.")

            if not regex_text.match(asunto):
                raise Exception("El asunto contiene caracteres inválidos.")

            # Validar email
            email_regex = re.compile(
                r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
            )
            if not email_regex.match(email):
                raise Exception("Email inválido.")

            # Obtener usuario_id
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (username,)
            )
            user = cursor.fetchone()
            user_id = user["id_usuario"] if user else None

            # Validar tipo de contacto
            vendedor_id_final = None
            pedido_id_final = None

            if tipo_contacto == "vendedor":
                if not vendedor_id or not pedido_id:
                    raise Exception(
                        "Debes seleccionar un pedido para contactar al vendedor."
                    )
                vendedor_id_final = int(vendedor_id)
                pedido_id_final = int(pedido_id)

            # Insertar mensaje
            cursor.execute(
                """
                INSERT INTO mensajes_contacto 
                (usuario_id, vendedor_id, pedido_id, tipo_contacto, nombre, email, asunto, mensaje, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'pendiente')
            """,
                (
                    user_id,
                    vendedor_id_final,
                    pedido_id_final,
                    tipo_contacto,
                    nombre,
                    email,
                    asunto,
                    mensaje,
                ),
            )

            mensaje_id = cursor.lastrowid
            mysql.connection.commit()

            # Enviar notificación por email
            try:
                if tipo_contacto == "admin":
                    # Obtener email del admin
                    cursor.execute(
                        "SELECT correo, nombre FROM usuarios WHERE rol = 'admin' LIMIT 1"
                    )
                    admin = cursor.fetchone()
                    if admin:
                        mensaje_data = {
                            "mensaje_id": mensaje_id,
                            "nombre": nombre,
                            "email": email,
                            "asunto": asunto,
                            "mensaje": mensaje,
                            "tipo_contacto": tipo_contacto,
                        }
                        enviar_notificacion_mensaje_nuevo(
                            admin["correo"], admin["nombre"], mensaje_data
                        )
                elif tipo_contacto == "vendedor" and vendedor_id_final:
                    # Obtener email del vendedor
                    cursor.execute(
                        "SELECT correo, nombre, nombre_negocio FROM usuarios WHERE id_usuario = %s",
                        (vendedor_id_final,),
                    )
                    vendedor = cursor.fetchone()
                    if vendedor:
                        mensaje_data = {
                            "mensaje_id": mensaje_id,
                            "nombre": nombre,
                            "email": email,
                            "asunto": asunto,
                            "mensaje": mensaje,
                            "tipo_contacto": tipo_contacto,
                        }
                        enviar_notificacion_mensaje_nuevo(
                            vendedor["correo"],
                            vendedor["nombre_negocio"] or vendedor["nombre"],
                            mensaje_data,
                        )
            except Exception as email_error:
                print(f"Error enviando notificación: {email_error}")
                # No fallar si el email no se envía

            cursor.close()

            msg = "¡Tu mensaje ha sido enviado exitosamente!"
            icon_type = "success"

        except Exception as e:
            try:
                mysql.connection.rollback()
            except:
                pass
            msg = str(e)
            icon_type = "error"

    return render_template(
        "contacto.html",
        logged_in=logged_in,
        username=username,
        msg=msg,
        icon_type=icon_type,
        pedidos_usuario=pedidos_usuario,
    )


# ...............................................................


@app.route("/admin/mensajes", methods=["GET"])
@admin_required
def admin_mensajes():
    username = session.get("username", "")

    # Limpiar mensajes flash irrelevantes
    get_flashed_messages()

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Obtener todos los mensajes con información del usuario y vendedor
        cursor.execute(
            """
            SELECT 
                m.*,
                u.nombre_usuario as usuario_nombre,
                v.nombre_usuario as vendedor_nombre,
                v.nombre_negocio,
                (SELECT COUNT(*) FROM respuestas_contacto WHERE mensaje_id = m.id) as num_respuestas
            FROM mensajes_contacto m
            LEFT JOIN usuarios u ON m.usuario_id = u.id_usuario
            LEFT JOIN usuarios v ON m.vendedor_id = v.id_usuario
            ORDER BY m.fecha_envio DESC
        """
        )
        mensajes = cursor.fetchall()

        cursor.close()

    except Exception as e:
        print(f"Error obteniendo mensajes: {e}")
        mensajes = []

    return render_template("admin_mensajes.html", username=username, mensajes=mensajes)


# ...............................................................


@app.route("/seller/mensajes", methods=["GET"])
@seller_required
def seller_mensajes():
    username = session.get("username", "")
    rol = session.get("rol")

    # Limpiar mensajes flash irrelevantes
    get_flashed_messages()

    # Si es admin, redirigir a la vista de admin
    if rol == "admin":
        return redirect(url_for("admin_mensajes"))

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Obtener ID del vendedor
        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (username,)
        )
        user = cursor.fetchone()

        if not user:
            cursor.close()
            flash("Usuario no encontrado.", "danger")
            return redirect(url_for("seller_dashboard"))

        vendedor_id = user["id_usuario"]

        # Obtener solo los mensajes dirigidos a este vendedor
        cursor.execute(
            """
            SELECT 
                m.*,
                u.nombre_usuario as usuario_nombre,
                (SELECT COUNT(*) FROM respuestas_contacto WHERE mensaje_id = m.id) as num_respuestas
            FROM mensajes_contacto m
            LEFT JOIN usuarios u ON m.usuario_id = u.id_usuario
            WHERE m.vendedor_id = %s
            ORDER BY m.fecha_envio DESC
        """,
            (vendedor_id,),
        )
        mensajes = cursor.fetchall()

        cursor.close()

    except Exception as e:
        print(f"Error obteniendo mensajes: {e}")
        mensajes = []

    return render_template("seller_mensajes.html", username=username, mensajes=mensajes)


# ...............................................................


@app.route("/responder_mensaje/<int:mensaje_id>", methods=["GET", "POST"])
def responder_mensaje(mensaje_id):
    username = session.get("username", "")
    rol = session.get("rol")

    # Limpiar mensajes flash irrelevantes al cargar la página (solo en GET)
    if request.method == "GET":
        # Consumir mensajes flash existentes para evitar mostrar mensajes antiguos
        get_flashed_messages()

    # Verificar permisos
    if rol not in ["admin", "vendedor"]:
        flash("No tienes permisos para acceder a esta página.", "danger")
        return redirect(url_for("home"))

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Obtener el mensaje
        cursor.execute(
            """
            SELECT 
                m.*,
                u.nombre_usuario as usuario_nombre,
                v.nombre_usuario as vendedor_nombre,
                v.nombre_negocio
            FROM mensajes_contacto m
            LEFT JOIN usuarios u ON m.usuario_id = u.id_usuario
            LEFT JOIN usuarios v ON m.vendedor_id = v.id_usuario
            WHERE m.id = %s
        """,
            (mensaje_id,),
        )
        mensaje = cursor.fetchone()

        if not mensaje:
            cursor.close()
            flash("Mensaje no encontrado.", "danger")
            return redirect(
                url_for("admin_mensajes" if rol == "admin" else "seller_mensajes")
            )

        # Verificar permisos del vendedor
        if rol == "vendedor":
            cursor.execute(
                "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
                (username,),
            )
            user = cursor.fetchone()
            if user and mensaje["vendedor_id"] != user["id_usuario"]:
                cursor.close()
                flash("No tienes permisos para responder este mensaje.", "danger")
                return redirect(url_for("seller_mensajes"))

        # Obtener respuestas anteriores
        cursor.execute(
            """
            SELECT 
                r.*,
                u.nombre_usuario as respondido_por_nombre,
                u.rol as respondido_por_rol
            FROM respuestas_contacto r
            LEFT JOIN usuarios u ON r.respondido_por = u.id_usuario
            WHERE r.mensaje_id = %s
            ORDER BY r.fecha_respuesta ASC
        """,
            (mensaje_id,),
        )
        respuestas = cursor.fetchall()

        cursor.close()

    except Exception as e:
        print(f"Error obteniendo mensaje: {e}")
        flash("Error al cargar el mensaje.", "danger")
        return redirect(
            url_for("admin_mensajes" if rol == "admin" else "seller_mensajes")
        )

    if request.method == "POST":
        try:
            respuesta_texto = request.form.get("respuesta", "").strip()

            if not respuesta_texto:
                raise Exception("La respuesta no puede estar vacía.")

            if len(respuesta_texto) > 2000:
                raise Exception("Respuesta muy larga (máx 2000 caracteres).")

            # Obtener ID del usuario que responde
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
                (username,),
            )
            user = cursor.fetchone()

            if not user:
                raise Exception("Usuario no encontrado.")

            respondido_por = user["id_usuario"]

            # Insertar respuesta
            cursor.execute(
                """
                INSERT INTO respuestas_contacto (mensaje_id, respondido_por, respuesta)
                VALUES (%s, %s, %s)
            """,
                (mensaje_id, respondido_por, respuesta_texto),
            )

            # Actualizar estado del mensaje
            cursor.execute(
                "UPDATE mensajes_contacto SET estado = 'respondido' WHERE id = %s",
                (mensaje_id,),
            )

            mysql.connection.commit()

            # Enviar notificación por email al usuario
            try:
                if mensaje["email"]:
                    mensaje_data = {
                        "asunto": mensaje["asunto"],
                        "mensaje": mensaje["mensaje"],
                    }
                    enviar_notificacion_respuesta(
                        mensaje["email"],
                        mensaje["nombre"],
                        mensaje_data,
                        respuesta_texto,
                        username,
                    )
            except Exception as email_error:
                print(f"Error enviando notificación de respuesta: {email_error}")
                # No fallar si el email no se envía

            cursor.close()

            flash("Respuesta enviada exitosamente.", "success")
            return redirect(
                url_for(
                    "responder_mensaje",
                    mensaje_id=mensaje_id,
                )
            )

        except Exception as e:
            try:
                mysql.connection.rollback()
            except:
                pass
            flash(f"Error al enviar respuesta: {str(e)}", "danger")

    return render_template(
        "responder_mensaje.html",
        username=username,
        mensaje=mensaje,
        respuestas=respuestas,
        rol=rol,
    )


# ...............................................................


@app.route("/cerrar_mensaje/<int:mensaje_id>", methods=["POST"])
def cerrar_mensaje(mensaje_id):
    rol = session.get("rol")

    if rol not in ["admin", "vendedor"]:
        return jsonify({"success": False, "message": "No autorizado"}), 403

    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Verificar permisos del vendedor
        if rol == "vendedor":
            username = session.get("username")
            cursor.execute(
                "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
                (username,),
            )
            user = cursor.fetchone()

            cursor.execute(
                "SELECT vendedor_id FROM mensajes_contacto WHERE id = %s",
                (mensaje_id,),
            )
            mensaje = cursor.fetchone()

            if not mensaje or (user and mensaje["vendedor_id"] != user["id_usuario"]):
                cursor.close()
                return (
                    jsonify(
                        {
                            "success": False,
                            "message": "No tienes permisos para cerrar este mensaje",
                        }
                    ),
                    403,
                )

        # Cerrar mensaje
        cursor.execute(
            "UPDATE mensajes_contacto SET estado = 'cerrado' WHERE id = %s",
            (mensaje_id,),
        )
        mysql.connection.commit()
        cursor.close()

        return jsonify({"success": True, "message": "Mensaje cerrado exitosamente"})

    except Exception as e:
        try:
            mysql.connection.rollback()
        except:
            pass
        return jsonify({"success": False, "message": str(e)}), 500


# ...............................................................


@app.route("/eliminar_mensaje/<int:mensaje_id>", methods=["POST"])
@admin_required
def eliminar_mensaje(mensaje_id):
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Las respuestas se eliminan automáticamente por CASCADE
        cursor.execute("DELETE FROM mensajes_contacto WHERE id = %s", (mensaje_id,))

        mysql.connection.commit()
        cursor.close()

        return jsonify({"success": True, "message": "Mensaje eliminado exitosamente"})

    except Exception as e:
        try:
            mysql.connection.rollback()
        except:
            pass
        return jsonify({"success": False, "message": str(e)}), 500


# ...............................................................
# RUTAS DE PAYPAL
# ...............................................................


@app.route("/create-paypal-order", methods=["POST"])
@login_required
@limiter.limit("10 per minute")
def create_paypal_order():
    """Crea una orden de PayPal con los productos del carrito"""
    try:
        # Obtener carrito del request
        data = request.get_json()
        carrito = data.get("carrito", {})

        if not carrito:
            return jsonify({"success": False, "message": "El carrito está vacío"}), 400

        # Guardar carrito en sesión para usarlo después
        session["carrito"] = carrito
        session.modified = True

        product_ids = list(carrito.keys())
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Obtener información de los productos CON DESCUENTOS Y STOCK
        placeholders = ",".join(["%s"] * len(product_ids))
        cursor.execute(
            f"""
            SELECT id, nombre, precio, stock, descuento, fecha_inicio_oferta, fecha_fin_oferta,
                   CASE 
                       WHEN descuento > 0 
                            AND (fecha_inicio_oferta IS NULL OR fecha_inicio_oferta <= NOW())
                            AND (fecha_fin_oferta IS NULL OR fecha_fin_oferta >= NOW())
                       THEN ROUND(precio * (1 - descuento / 100), 2)
                       ELSE precio
                   END as precio_final
            FROM productos 
            WHERE id IN ({placeholders})
            """,
            product_ids,
        )
        productos_data = cursor.fetchall()
        
        # VALIDACIÓN DE STOCK - CRÍTICO
        productos_dict = {str(p["id"]): p for p in productos_data}
        productos_sin_stock = []
        
        for product_id, quantity in carrito.items():
            if product_id not in productos_dict:
                cursor.close()
                return jsonify({
                    "success": False, 
                    "message": f"Producto no encontrado"
                }), 400
            
            producto = productos_dict[product_id]
            if producto['stock'] < quantity:
                productos_sin_stock.append({
                    "nombre": producto['nombre'],
                    "stock_disponible": producto['stock'],
                    "cantidad_solicitada": quantity
                })
        
        # Si hay productos sin stock, retornar error
        if productos_sin_stock:
            mensaje = "Stock insuficiente para: "
            detalles = [f"{p['nombre']} (disponible: {p['stock_disponible']}, solicitado: {p['cantidad_solicitada']})" 
                       for p in productos_sin_stock]
            cursor.close()
            return jsonify({
                "success": False, 
                "message": mensaje + ", ".join(detalles)
            }), 400

        # Construir items para PayPal CON PRECIOS CON DESCUENTO
        total = 0.0
        items_for_paypal = []
        
        for product_id, quantity in carrito.items():
            if product_id in productos_dict:
                producto = productos_dict[product_id]
                precio_final = float(producto["precio_final"])  # Precio con descuento aplicado
                subtotal = precio_final * quantity
                total += subtotal

                items_for_paypal.append(
                    {
                        "name": producto["nombre"][:127],  # PayPal limit
                        "unit_amount": {
                            "currency_code": "USD",
                            "value": f"{precio_final:.2f}",
                        },
                        "quantity": str(quantity),
                    }
                )

        # Obtener token de acceso de PayPal
        token_url = f"{app.config['PAYPAL_API_BASE_URL']}/v1/oauth2/token"
        token_response = requests.post(
            token_url,
            headers={"Accept": "application/json"},
            auth=(app.config["PAYPAL_CLIENT_ID"], app.config["PAYPAL_CLIENT_SECRET"]),
            data={"grant_type": "client_credentials"},
        )

        if token_response.status_code != 200:
            raise Exception("Error obteniendo token de PayPal")

        access_token = token_response.json()["access_token"]

        # Crear orden en PayPal
        order_url = f"{app.config['PAYPAL_API_BASE_URL']}/v2/checkout/orders"
        order_payload = {
            "intent": "CAPTURE",
            "purchase_units": [
                {
                    "amount": {
                        "currency_code": "USD",
                        "value": f"{total:.2f}",
                        "breakdown": {
                            "item_total": {
                                "currency_code": "USD",
                                "value": f"{total:.2f}",
                            }
                        },
                    },
                    "items": items_for_paypal,
                }
            ],
            "application_context": {
                "return_url": f"{APP_BASE_URL}/paypal-success",
                "cancel_url": f"{APP_BASE_URL}/paypal-cancel",
                "brand_name": "Blushberry",
                "user_action": "PAY_NOW",
                "shipping_preference": "NO_SHIPPING",
            },
        }

        order_response = requests.post(
            order_url,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}",
            },
            json=order_payload,
        )

        if order_response.status_code != 201:
            raise Exception(f"Error creando orden de PayPal: {order_response.text}")

        order_data = order_response.json()
        paypal_order_id = order_data["id"]

        # Guardar orden en la base de datos
        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
            (session["username"],),
        )
        user = cursor.fetchone()
        user_id = user["id_usuario"]

        cursor.execute(
            """
            INSERT INTO pedidos (usuario_id, total, estado_pedido, metodo_pago, paypal_order_id,
                nombre_contacto, apellido_contacto, email_contacto, telefono_contacto,
                direccion_envio, ciudad, estado_envio, codigo_postal, pais)
            VALUES (%s, %s, 'pendiente', 'paypal', %s, '', '', '', '', '', '', '', '', '')
        """,
            (user_id, total, paypal_order_id),
        )
        mysql.connection.commit()

        order_id = cursor.lastrowid

        # Guardar detalles de la orden CON PRECIOS CON DESCUENTO
        for product_id, quantity in session["carrito"].items():
            if product_id in productos_dict:
                producto = productos_dict[product_id]
                precio_final = float(producto["precio_final"])  # Precio con descuento aplicado
                subtotal = precio_final * quantity

                cursor.execute(
                    """
                    INSERT INTO detalle_pedidos 
                    (pedido_id, producto_id, nombre, cantidad, precio_unitario, subtotal)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """,
                    (
                        order_id,
                        product_id,
                        producto["nombre"],
                        quantity,
                        precio_final,
                        subtotal,
                    ),
                )

        mysql.connection.commit()
        cursor.close()

        # Obtener URL de aprobación
        approval_url = None
        for link in order_data.get("links", []):
            if link["rel"] == "approve":
                approval_url = link["href"]
                break

        return jsonify(
            {"success": True, "order_id": paypal_order_id, "approval_url": approval_url}
        )

    except Exception as e:
        print(f"Error creando orden de PayPal: {e}")
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500


# ...............................................................


@app.route("/paypal-success")
def paypal_success():
    """Procesa el pago exitoso de PayPal"""
    try:
        paypal_order_id = request.args.get("token")
        payer_id = request.args.get("PayerID")

        if not paypal_order_id:
            return render_template_string("""
<!DOCTYPE html>
<html>
<head><title>Error</title></head>
<body>
    <script>
        if (window.opener) {
            window.opener.postMessage({type: 'PAYPAL_ERROR', error: 'Orden inválida'}, '*');
            setTimeout(() => window.close(), 1000);
        } else {
            window.location.href = '/';
        }
    </script>
</body>
</html>
            """)

        # Obtener token de acceso
        token_url = f"{app.config['PAYPAL_API_BASE_URL']}/v1/oauth2/token"
        token_response = requests.post(
            token_url,
            headers={"Accept": "application/json"},
            auth=(app.config["PAYPAL_CLIENT_ID"], app.config["PAYPAL_CLIENT_SECRET"]),
            data={"grant_type": "client_credentials"},
        )
        access_token = token_response.json()["access_token"]

        # Capturar el pago
        capture_url = f"{app.config['PAYPAL_API_BASE_URL']}/v2/checkout/orders/{paypal_order_id}/capture"
        capture_response = requests.post(
            capture_url,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}",
            },
        )

        if capture_response.status_code not in [200, 201]:
            raise Exception(f"Error capturando pago: {capture_response.text}")

        capture_data = capture_response.json()

        if capture_data["status"] == "COMPLETED":
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

            # Actualizar estado de la orden
            cursor.execute(
                "UPDATE pedidos SET estado_pedido = 'pagado', paypal_payer_id = %s WHERE paypal_order_id = %s",
                (payer_id, paypal_order_id),
            )
            mysql.connection.commit()

            # Obtener datos de la orden para el email
            cursor.execute(
                "SELECT p.*, u.correo as email FROM pedidos p JOIN usuarios u ON p.usuario_id = u.id_usuario WHERE p.paypal_order_id = %s",
                (paypal_order_id,),
            )
            order = cursor.fetchone()

            cursor.execute(
                """
                SELECT dp.*, pr.nombre as nombre_producto
                FROM detalle_pedidos dp
                LEFT JOIN productos pr ON dp.producto_id = pr.id
                WHERE dp.pedido_id = %s
                """,
                (order["id"],),
            )
            order_items = cursor.fetchall()
            cursor.close()

            # Enviar email de confirmación
            try:
                send_order_confirmation_email(order, order_items, order["email"])
            except Exception as email_error:
                print(f"⚠️ Error enviando email (no crítico): {email_error}")

            # Limpiar carrito
            session.pop("carrito", None)
            session.modified = True

            # Guardar en localStorage y cerrar popup inmediatamente
            return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Pago Exitoso</title>
    <meta charset="UTF-8">
    <style>
        body {
            font-family: Arial, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: white;
        }
        .container {
            text-align: center;
            padding: 40px;
            background: rgba(255, 255, 255, 0.15);
            border-radius: 20px;
            backdrop-filter: blur(10px);
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }
        .checkmark {
            font-size: 100px;
            animation: scaleIn 0.3s ease-out;
            margin-bottom: 20px;
        }
        @keyframes scaleIn {
            from { transform: scale(0); opacity: 0; }
            to { transform: scale(1); opacity: 1; }
        }
        h1 { 
            margin: 0 0 10px 0; 
            font-size: 32px;
            font-weight: 700;
        }
        p { 
            opacity: 0.95; 
            font-size: 16px;
            margin: 5px 0;
        }
        .small {
            font-size: 13px;
            opacity: 0.8;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="checkmark">✓</div>
        <h1>¡Pago Completado!</h1>
        <p>Tu pedido ha sido procesado exitosamente</p>
        <p class="small">Cerrando ventana...</p>
    </div>
    <script>
        console.log('PayPal Success - Guardando datos...');
        
        // Guardar en localStorage para que la ventana principal lo detecte
        localStorage.setItem('paypal_payment_success', JSON.stringify({
            orderId: '{{ order_id }}',
            paypalOrderId: '{{ paypal_order_id }}',
            timestamp: Date.now()
        }));
        
        console.log('Datos guardados en localStorage');
        
        // Intentar enviar postMessage también
        try {
            if (window.opener && !window.opener.closed) {
                console.log('Enviando postMessage a ventana principal...');
                window.opener.postMessage({
                    type: 'PAYPAL_SUCCESS',
                    orderId: '{{ order_id }}',
                    paypalOrderId: '{{ paypal_order_id }}'
                }, '*');
                console.log('PostMessage enviado');
            }
        } catch (e) {
            console.error('Error enviando postMessage:', e);
        }
        
        // Cerrar ventana inmediatamente
        setTimeout(() => {
            console.log('Cerrando ventana...');
            window.close();
            
            // Si no se puede cerrar (algunas restricciones del navegador), redirigir
            setTimeout(() => {
                if (!window.closed) {
                    console.log('No se pudo cerrar, redirigiendo...');
                    window.location.href = '/order-confirmation/{{ paypal_order_id }}';
                }
            }, 500);
        }, 1500);
    </script>
</body>
</html>
            """, order_id=order["id"], paypal_order_id=paypal_order_id)
        else:
            raise Exception("Pago no completado")

    except Exception as e:
        print(f"❌ Error procesando éxito de PayPal: {e}")
        import traceback

        traceback.print_exc()
        
        # Si se abrió en popup, enviar mensaje de error
        return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Error en el Pago</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
        }
        .container {
            text-align: center;
            padding: 40px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            backdrop-filter: blur(10px);
        }
        .error-icon { font-size: 80px; }
        h1 { margin: 20px 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="error-icon">✗</div>
        <h1>Error en el Pago</h1>
        <p>Hubo un problema procesando tu pago</p>
        <p style="font-size: 12px; margin-top: 20px;">Esta ventana se cerrará automáticamente</p>
    </div>
    <script>
        if (window.opener) {
            window.opener.postMessage({
                type: 'PAYPAL_ERROR',
                error: 'Error procesando el pago'
            }, '*');
            setTimeout(() => window.close(), 2000);
        } else {
            setTimeout(() => window.location.href = '/', 2000);
        }
    </script>
</body>
</html>
        """)


# ...............................................................


@app.route("/paypal-cancel")
@login_required
def paypal_cancel():
    """Maneja la cancelación del pago de PayPal"""
    paypal_order_id = request.args.get("token")

    if paypal_order_id:
        cursor = mysql.connection.cursor()
        cursor.execute(
            """
            UPDATE pedidos 
            SET estado_pedido = 'cancelado'
            WHERE paypal_order_id = %s
        """,
            (paypal_order_id,),
        )
        mysql.connection.commit()
        cursor.close()

    flash("Cancelaste el pago. Tu carrito sigue guardado.", "warning")
    return redirect(url_for("home"))


# ...............................................................


@app.route("/order-confirmation/<order_id>")
def order_confirmation(order_id):
    """Muestra la confirmación de la orden"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Buscar la orden por paypal_order_id
        cursor.execute(
            "SELECT p.*, u.nombre_usuario as username, u.correo as email FROM pedidos p JOIN usuarios u ON p.usuario_id = u.id_usuario WHERE p.paypal_order_id = %s",
            (order_id,),
        )
        order = cursor.fetchone()

        if not order:
            cursor.close()
            flash("Orden no encontrada.", "danger")
            return redirect(url_for("home"))

        cursor.execute(
            "SELECT d.*, p.imagen_url as imagen, COALESCE(d.nombre, p.nombre) as nombre_producto FROM detalle_pedidos d LEFT JOIN productos p ON d.producto_id = p.id WHERE d.pedido_id = %s",
            (order["id"],),
        )
        order_items = cursor.fetchall()
        cursor.close()

        return render_template(
            "order_confirmation.html", 
            order=order, 
            order_items=order_items,
            logged_in=True if "username" in session else False,
            username=session.get("username", "")
        )
    except Exception as e:
        print(f"Error cargando confirmación de orden: {e}")
        import traceback

        traceback.print_exc()
        flash("Error cargando detalles de la orden.", "danger")
        return redirect(url_for("home"))


# ...............................................................


@app.route("/historial-compras")
@login_required
def historial_compras():
    """Muestra el historial de compras del usuario"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Obtener usuario
        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
            (session["username"],),
        )
        user = cursor.fetchone()
        
        if not user:
            flash("Usuario no encontrado.", "danger")
            return redirect(url_for("home"))
        
        # Obtener pedidos del usuario
        cursor.execute(
            """
            SELECT 
                p.id,
                p.total,
                p.estado_pedido,
                p.metodo_pago,
                p.fecha_creacion,
                p.paypal_order_id,
                TIMESTAMPDIFF(HOUR, p.fecha_creacion, NOW()) as horas_transcurridas
            FROM pedidos p
            WHERE p.usuario_id = %s
            ORDER BY p.fecha_creacion DESC
            """,
            (user["id_usuario"],),
        )
        pedidos = cursor.fetchall()
        
        # Obtener detalles de cada pedido
        for pedido in pedidos:
            # Verificar si la columna 'nombre' existe en detalle_pedidos
            cursor.execute("SHOW COLUMNS FROM detalle_pedidos LIKE 'nombre'")
            tiene_nombre = cursor.fetchone() is not None
            
            if tiene_nombre:
                cursor.execute(
                    """
                    SELECT 
                        d.cantidad,
                        d.precio_unitario,
                        d.subtotal,
                        COALESCE(d.nombre, p.nombre, 'Producto') as nombre_producto,
                        p.imagen_url
                    FROM detalle_pedidos d
                    LEFT JOIN productos p ON d.producto_id = p.id
                    WHERE d.pedido_id = %s
                    """,
                    (pedido["id"],),
                )
            else:
                cursor.execute(
                    """
                    SELECT 
                        d.cantidad,
                        d.precio_unitario,
                        d.subtotal,
                        COALESCE(p.nombre, 'Producto') as nombre_producto,
                        p.imagen_url
                    FROM detalle_pedidos d
                    LEFT JOIN productos p ON d.producto_id = p.id
                    WHERE d.pedido_id = %s
                    """,
                    (pedido["id"],),
                )
            pedido["productos"] = cursor.fetchall()
            
            # Determinar si puede cancelar (menos de 5 horas y estado pagado)
            pedido["puede_cancelar"] = (
                pedido["horas_transcurridas"] < 5 
                and pedido["estado_pedido"] == "pagado"
            )
        
        cursor.close()
        
        return render_template(
            "historial_compras.html",
            pedidos=pedidos,
            username=session["username"],
        )
        
    except Exception as e:
        print(f"Error cargando historial: {e}")
        import traceback
        traceback.print_exc()
        flash("Error cargando historial de compras.", "danger")
        return redirect(url_for("home"))


# ...............................................................


@app.route("/cancelar-pedido/<int:pedido_id>", methods=["POST"])
@login_required
def cancelar_pedido(pedido_id):
    """Permite al usuario cancelar un pedido dentro de las 5 horas"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Obtener usuario
        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s",
            (session["username"],),
        )
        user = cursor.fetchone()
        
        # Verificar que el pedido pertenece al usuario
        cursor.execute(
            """
            SELECT 
                p.*,
                TIMESTAMPDIFF(HOUR, p.fecha_creacion, NOW()) as horas_transcurridas
            FROM pedidos p
            WHERE p.id = %s AND p.usuario_id = %s
            """,
            (pedido_id, user["id_usuario"]),
        )
        pedido = cursor.fetchone()
        
        if not pedido:
            return jsonify({"success": False, "message": "Pedido no encontrado."}), 404
        
        # Verificar que no han pasado más de 5 horas
        if pedido["horas_transcurridas"] >= 5:
            return jsonify({
                "success": False,
                "message": "El tiempo para cancelar este pedido ha expirado (máximo 5 horas)."
            }), 400
        
        # Verificar que el pedido esté en estado pagado
        if pedido["estado_pedido"] != "pagado":
            return jsonify({
                "success": False,
                "message": f"No se puede cancelar un pedido en estado '{pedido['estado_pedido']}'."
            }), 400
        
        # Actualizar estado del pedido
        cursor.execute(
            "UPDATE pedidos SET estado_pedido = 'cancelado' WHERE id = %s",
            (pedido_id,),
        )
        mysql.connection.commit()
        cursor.close()
        
        return jsonify({
            "success": True,
            "message": "Pedido cancelado exitosamente."
        })
        
    except Exception as e:
        print(f"Error cancelando pedido: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "message": "Error al cancelar el pedido."
        }), 500


# ...............................................................


@app.route("/vendedor/historial-ventas")
@seller_required
def vendedor_historial_ventas():
    """Historial de ventas del vendedor"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Obtener usuario vendedor
        cursor.execute(
            "SELECT id_usuario, nombre_negocio FROM usuarios WHERE nombre_usuario = %s",
            (session["username"],),
        )
        user = cursor.fetchone()
        
        if not user:
            flash("Usuario no encontrado.", "danger")
            return redirect(url_for("home"))
        
        # Obtener ventas del vendedor
        cursor.execute(
            """
            SELECT DISTINCT
                ped.id,
                ped.total,
                ped.estado_pedido,
                ped.metodo_pago,
                ped.fecha_creacion,
                u.nombre as cliente_nombre,
                u.correo as cliente_email
            FROM pedidos ped
            INNER JOIN detalle_pedidos dp ON ped.id = dp.pedido_id
            INNER JOIN productos p ON dp.producto_id = p.id
            INNER JOIN usuarios u ON ped.usuario_id = u.id_usuario
            WHERE p.usuario_id = %s
            ORDER BY ped.fecha_creacion DESC
            """,
            (user["id_usuario"],),
        )
        ventas = cursor.fetchall()
        
        # Obtener detalles de cada venta
        for venta in ventas:
            cursor.execute(
                """
                SELECT 
                    d.cantidad,
                    d.precio_unitario,
                    d.subtotal,
                    COALESCE(d.nombre, p.nombre) as nombre_producto,
                    p.imagen_url
                FROM detalle_pedidos d
                LEFT JOIN productos p ON d.producto_id = p.id
                WHERE d.pedido_id = %s AND p.usuario_id = %s
                """,
                (venta["id"], user["id_usuario"]),
            )
            venta["productos"] = cursor.fetchall()
            
            # Calcular total de items del vendedor
            venta["total_vendedor"] = sum(item["subtotal"] for item in venta["productos"])
        
        # Calcular estadísticas
        cursor.execute(
            """
            SELECT 
                COUNT(DISTINCT ped.id) as total_ventas,
                SUM(dp.subtotal) as ingresos_totales,
                COUNT(DISTINCT CASE WHEN ped.estado_pedido = 'pagado' THEN ped.id END) as ventas_pagadas,
                COUNT(DISTINCT CASE WHEN ped.estado_pedido = 'cancelado' THEN ped.id END) as ventas_canceladas
            FROM pedidos ped
            INNER JOIN detalle_pedidos dp ON ped.id = dp.pedido_id
            INNER JOIN productos p ON dp.producto_id = p.id
            WHERE p.usuario_id = %s
            """,
            (user["id_usuario"],),
        )
        stats = cursor.fetchone()
        
        cursor.close()
        
        return render_template(
            "vendedor_historial_ventas.html",
            ventas=ventas,
            stats=stats,
            username=session["username"],
            nombre_negocio=user["nombre_negocio"],
        )
        
    except Exception as e:
        print(f"Error cargando historial de ventas: {e}")
        import traceback
        traceback.print_exc()
        flash("Error cargando historial de ventas.", "danger")
        return redirect(url_for("seller_dashboard"))


# ...............................................................


@app.route("/admin/historial-ventas")
@admin_required
def admin_historial_ventas():
    """Historial de todas las ventas (Admin)"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Obtener todas las ventas
        cursor.execute(
            """
            SELECT 
                ped.id,
                ped.total,
                ped.estado_pedido,
                ped.metodo_pago,
                ped.fecha_creacion,
                u.nombre as cliente_nombre,
                u.correo as cliente_email,
                u.nombre_usuario as cliente_username
            FROM pedidos ped
            INNER JOIN usuarios u ON ped.usuario_id = u.id_usuario
            ORDER BY ped.fecha_creacion DESC
            """,
        )
        ventas = cursor.fetchall()
        
        # Obtener detalles de cada venta
        for venta in ventas:
            cursor.execute(
                """
                SELECT 
                    d.cantidad,
                    d.precio_unitario,
                    d.subtotal,
                    COALESCE(d.nombre, p.nombre) as nombre_producto,
                    p.imagen_url,
                    v.nombre_negocio as vendedor_negocio,
                    v.nombre as vendedor_nombre
                FROM detalle_pedidos d
                LEFT JOIN productos p ON d.producto_id = p.id
                LEFT JOIN usuarios v ON p.usuario_id = v.id_usuario
                WHERE d.pedido_id = %s
                """,
                (venta["id"],),
            )
            venta["productos"] = cursor.fetchall()
        
        # Calcular estadísticas generales
        cursor.execute(
            """
            SELECT 
                COUNT(*) as total_ventas,
                SUM(total) as ingresos_totales,
                COUNT(CASE WHEN estado_pedido = 'pagado' THEN 1 END) as ventas_pagadas,
                COUNT(CASE WHEN estado_pedido = 'cancelado' THEN 1 END) as ventas_canceladas,
                COUNT(CASE WHEN estado_pedido = 'enviado' THEN 1 END) as ventas_enviadas,
                COUNT(CASE WHEN estado_pedido = 'entregado' THEN 1 END) as ventas_entregadas
            FROM pedidos
            """,
        )
        stats = cursor.fetchone()
        
        # Top vendedores
        cursor.execute(
            """
            SELECT 
                v.nombre_negocio,
                v.nombre as vendedor_nombre,
                COUNT(DISTINCT ped.id) as total_ventas,
                SUM(dp.subtotal) as ingresos
            FROM pedidos ped
            INNER JOIN detalle_pedidos dp ON ped.id = dp.pedido_id
            INNER JOIN productos p ON dp.producto_id = p.id
            INNER JOIN usuarios v ON p.usuario_id = v.id_usuario
            WHERE v.rol = 'vendedor'
            GROUP BY v.id_usuario
            ORDER BY ingresos DESC
            LIMIT 5
            """,
        )
        top_vendedores = cursor.fetchall()
        
        cursor.close()
        
        return render_template(
            "admin_historial_ventas.html",
            ventas=ventas,
            stats=stats,
            top_vendedores=top_vendedores,
            username=session["username"],
        )
        
    except Exception as e:
        print(f"Error cargando historial de ventas: {e}")
        import traceback
        traceback.print_exc()
        flash("Error cargando historial de ventas.", "danger")
        return redirect(url_for("dashboard"))


# ...............................................................


@app.route("/admin/descargar-reporte")
@admin_required
def admin_descargar_reporte():
    """Genera y descarga un reporte PDF de ventas para el admin"""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.pdfgen import canvas
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
        
        # Crear buffer para el PDF
        buffer = io.BytesIO()
        
        # Crear el documento
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        elements = []
        
        # Estilos personalizados
        styles = getSampleStyleSheet()
        
        # Estilo para el título
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#D43F54'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        # Estilo para subtítulos
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#666666'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        # Estilo para secciones
        section_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#D43F54'),
            spaceAfter=12,
            fontName='Helvetica-Bold'
        )
        
        # Obtener datos
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Estadísticas generales
        cursor.execute(
            """
            SELECT 
                COUNT(*) as total_pedidos,
                SUM(CASE WHEN estado_pedido = 'pagado' THEN total ELSE 0 END) as ventas_totales,
                COUNT(CASE WHEN estado_pedido = 'pagado' THEN 1 END) as ventas_pagadas,
                COUNT(CASE WHEN estado_pedido = 'cancelado' THEN 1 END) as ventas_canceladas,
                COUNT(CASE WHEN DATE(fecha_creacion) = CURDATE() THEN 1 END) as pedidos_hoy
            FROM pedidos
            """
        )
        stats = cursor.fetchone()
        
        # Top 5 productos más vendidos
        cursor.execute(
            """
            SELECT 
                COALESCE(d.nombre, p.nombre) as producto,
                SUM(d.cantidad) as cantidad_vendida,
                SUM(d.subtotal) as ingresos
            FROM detalle_pedidos d
            LEFT JOIN productos p ON d.producto_id = p.id
            INNER JOIN pedidos ped ON d.pedido_id = ped.id
            WHERE ped.estado_pedido = 'pagado'
            GROUP BY d.producto_id
            ORDER BY cantidad_vendida DESC
            LIMIT 5
            """
        )
        top_productos = cursor.fetchall()
        
        # Ventas por mes (últimos 6 meses)
        cursor.execute(
            """
            SELECT 
                DATE_FORMAT(fecha_creacion, '%Y-%m') as mes,
                COUNT(*) as total_pedidos,
                SUM(total) as ingresos
            FROM pedidos
            WHERE estado_pedido = 'pagado'
            AND fecha_creacion >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
            GROUP BY DATE_FORMAT(fecha_creacion, '%Y-%m')
            ORDER BY mes DESC
            """
        )
        ventas_mensuales = cursor.fetchall()
        
        cursor.close()
        
        # Construir el PDF
        # Título
        elements.append(Paragraph("BLUSHBERRY", title_style))
        elements.append(Paragraph("Reporte de Ventas - Panel de Administración", subtitle_style))
        elements.append(Paragraph(f"Generado el {datetime.now().strftime('%d de %B, %Y')}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Estadísticas Generales
        elements.append(Paragraph("📊 Estadísticas Generales", section_style))
        
        stats_data = [
            ['Métrica', 'Valor'],
            ['Total de Pedidos', str(stats['total_pedidos'] or 0)],
            ['Ventas Totales', f"${stats['ventas_totales'] or 0:.2f}"],
            ['Pedidos Pagados', str(stats['ventas_pagadas'] or 0)],
            ['Pedidos Cancelados', str(stats['ventas_canceladas'] or 0)],
            ['Pedidos Hoy', str(stats['pedidos_hoy'] or 0)],
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D43F54')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F9F9F9')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E0E0E0')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(stats_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Top Productos
        if top_productos:
            elements.append(Paragraph("🏆 Top 5 Productos Más Vendidos", section_style))
            
            productos_data = [['Producto', 'Cantidad', 'Ingresos']]
            for prod in top_productos:
                productos_data.append([
                    prod['producto'][:40],
                    str(prod['cantidad_vendida']),
                    f"${prod['ingresos']:.2f}"
                ])
            
            productos_table = Table(productos_data, colWidths=[3*inch, 1*inch, 1.5*inch])
            productos_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D43F54')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F9F9F9')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E0E0E0')),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('PADDING', (0, 0), (-1, -1), 8),
            ]))
            
            elements.append(productos_table)
            elements.append(Spacer(1, 0.3*inch))
        
        # Ventas Mensuales
        if ventas_mensuales:
            elements.append(Paragraph("📈 Ventas Mensuales (Últimos 6 Meses)", section_style))
            
            meses_data = [['Mes', 'Pedidos', 'Ingresos']]
            for venta in ventas_mensuales:
                # Formatear mes
                mes_fecha = datetime.strptime(venta['mes'], '%Y-%m')
                mes_texto = mes_fecha.strftime('%B %Y')
                
                meses_data.append([
                    mes_texto,
                    str(venta['total_pedidos']),
                    f"${venta['ingresos']:.2f}"
                ])
            
            meses_table = Table(meses_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
            meses_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D43F54')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F9F9F9')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E0E0E0')),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('PADDING', (0, 0), (-1, -1), 8),
            ]))
            
            elements.append(meses_table)
        
        # Footer
        elements.append(Spacer(1, 0.5*inch))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#999999'),
            alignment=TA_CENTER
        )
        elements.append(Paragraph("© 2025 Blushberry. Todos los derechos reservados.", footer_style))
        elements.append(Paragraph("Este reporte es confidencial y solo para uso interno.", footer_style))
        
        # Construir PDF
        doc.build(elements)
        
        # Preparar respuesta
        buffer.seek(0)
        fecha_archivo = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'Blushberry_Reporte_Ventas_{fecha_archivo}.pdf',
            mimetype='application/pdf'
        )
        
    except ImportError:
        flash("Error: La librería ReportLab no está instalada. Ejecuta: pip install reportlab", "danger")
        return redirect(url_for("dashboard"))
    except Exception as e:
        print(f"Error generando reporte PDF: {e}")
        import traceback
        traceback.print_exc()
        flash("Error generando el reporte PDF.", "danger")
        return redirect(url_for("dashboard"))


# ...............................................................


@app.route('/recovery', methods=['POST'])
@limiter.limit("3 per hour")
def recovery():
    try:
        data = request.get_json()
        username = data.get('username', '').strip()

        if not username:
            return jsonify({'success': False, 'message': 'Usuario requerido'}), 400

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT correo, nombre FROM usuarios WHERE nombre_usuario = %s", (username,))
        user = cursor.fetchone()
        cursor.close()

        if user:
            user_email = user['correo']
            user_name = user['nombre']
            token = generate_recovery_token(user_email)
            reset_url = url_for('reset_password', token=token, _external=True)

            email_html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: 'Inter', Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
        .container {{ max-width: 600px; margin: 20px auto; background: #fff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); }}
        .header {{ background: linear-gradient(135deg, #ffd6d9 0%, #fce4dc 100%); padding: 50px 40px; text-align: center; }}
        .header h1 {{ margin: 0; font-family: 'Playfair Display', Georgia, serif; font-size: 42px; font-weight: 700; color: #1a1a1a; letter-spacing: 1px; }}
        .header p {{ margin: 12px 0 0; font-size: 12px; letter-spacing: 3px; text-transform: uppercase; color: #666; }}
        .content {{ padding: 40px; }}
        .badge {{ display: inline-block; padding: 10px 24px; background-color: #fff3cd; border-radius: 25px; margin-bottom: 20px; color: #856404; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; }}
        .btn {{ display: inline-block; background: linear-gradient(45deg, #ff9a9e 0%, #fad0c4 99%); color: #1a1a1a; padding: 15px 40px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
        .footer {{ background: #1a1a1a; color: #fff; padding: 30px; text-align: center; font-size: 14px; }}
        .warning {{ background: #fff3cd; border-left: 4px solid: #ffc107; padding: 15px; margin: 20px 0; border-radius: 5px; color: #856404; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💄 Blushberry</h1>
            <p>Belleza Etérea</p>
        </div>
        <div class="content">
            <span class="badge">🔐 RECUPERACIÓN DE CONTRASEÑA</span>
            <h2 style="color: #333; margin-top: 10px; font-family: 'Playfair Display', Georgia, serif;">Hola {user_name},</h2>
            <p style="color: #666; line-height: 1.6;">
                Recibimos una solicitud para restablecer la contraseña de tu cuenta en Blushberry.
            </p>
            <p style="color: #666; line-height: 1.6;">
                Haz clic en el botón de abajo para crear una nueva contraseña:
            </p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{reset_url}" class="btn">Restablecer Contraseña</a>
            </div>
            <p style="color: #999; font-size: 13px; line-height: 1.6;">
                O copia y pega este enlace en tu navegador:<br>
                <a href="{reset_url}" style="color: #d8a48f; word-break: break-all;">{reset_url}</a>
            </p>
            <div class="warning">
                <strong>⚠️ Importante:</strong> Este enlace expirará en 1 hora por seguridad.
            </div>
            <p style="color: #666; font-size: 14px; margin-top: 25px;">
                Si no solicitaste este cambio, puedes ignorar este correo de forma segura.
            </p>
        </div>
        <div class="footer">
            <p><strong>Blushberry</strong></p>
            <p style="margin-top: 10px; opacity: 0.8;">© 2025 Blushberry. Todos los derechos reservados.</p>
        </div>
    </div>
</body>
</html>
"""

            msg = Message(
                subject="🔐 Recuperación de Contraseña - Blushberry",
                recipients=[user_email],
                html=email_html
            )
            mail.send(msg)

            return jsonify({
                'success': True,
                'message': 'Se ha enviado un correo de recuperación a tu email registrado.'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Usuario no encontrado.'
            }), 404

    except Exception as e:
        print(f"Error en recovery: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'Error del servidor'}), 500


# ...............................................................


@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = confirm_recovery_token(token)
    
    if not email:
        flash('El enlace de recuperación es inválido o ha expirado.', 'error')
        return redirect(url_for('home'))

    if request.method == 'POST':
        try:
            new_password = request.form.get('new_password', '').strip()
            confirm_password = request.form.get('confirm_password', '').strip()

            if not new_password or not confirm_password:
                flash('Todos los campos son requeridos.', 'warning')
                return render_template('reset_password.html', token=token)

            if new_password != confirm_password:
                flash('Las contraseñas no coinciden.', 'warning')
                return render_template('reset_password.html', token=token)

            password_regex = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"
            if not re.search(password_regex, new_password):
                flash('La contraseña debe tener al menos 8 caracteres, una mayúscula, una minúscula y un número.', 'warning')
                return render_template('reset_password.html', token=token)

            hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
            
            cursor = mysql.connection.cursor()
            cursor.execute("UPDATE usuarios SET password = %s WHERE correo = %s", (hashed_password, email))
            mysql.connection.commit()
            cursor.close()

            flash('Tu contraseña ha sido actualizada exitosamente. Ya puedes iniciar sesión.', 'success')
            return redirect(url_for('home'))

        except Exception as e:
            print(f"Error actualizando contraseña: {e}")
            flash('Error al actualizar la contraseña.', 'error')
            return render_template('reset_password.html', token=token)

    return render_template('reset_password.html', token=token)


# ...............................................................


@app.route("/api/newsletter", methods=["POST"])
@limiter.limit("3 per hour")
def newsletter_subscribe():
    """Endpoint para suscripción al newsletter"""
    try:
        data = request.get_json()
        email = data.get("email", "").strip()

        if not email:
            return jsonify({"success": False, "message": "Email requerido"}), 400

        # Validar formato de email
        import re

        email_regex = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
        if not re.match(email_regex, email):
            return jsonify({"success": False, "message": "Email inválido"}), 400

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Verificar si el email ya está suscrito
        cursor.execute("SELECT * FROM newsletter WHERE email = %s", (email,))
        existing = cursor.fetchone()

        if existing:
            cursor.close()
            return jsonify(
                {"success": False, "message": "Este email ya está suscrito"}
            ), 400

        # Insertar nuevo suscriptor
        cursor.execute(
            "INSERT INTO newsletter (email, fecha_suscripcion) VALUES (%s, NOW())",
            (email,),
        )
        mysql.connection.commit()
        cursor.close()

        # Enviar email de bienvenida (opcional)
        try:
            msg = Message(
                subject="¡Bienvenida a Blushberry! 💄",
                recipients=[email],
                html=f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                    <style>
                        body {{ font-family: Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 0; }}
                        .container {{ max-width: 600px; margin: 20px auto; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                        .header {{ background: linear-gradient(135deg, #ffd6d9 0%, #fce4dc 100%); padding: 40px; text-align: center; }}
                        .header h1 {{ margin: 0; font-size: 36px; color: #1a1a1a; }}
                        .content {{ padding: 40px; }}
                        .footer {{ background: #2d2d2d; color: #fff; padding: 20px; text-align: center; }}
                    </style>
                </head>
                <body>
                    <div class="container">
                        <div class="header">
                            <h1>💄 Blushberry</h1>
                            <p style="margin: 10px 0 0; color: #666;">Belleza Etérea</p>
                        </div>
                        <div class="content">
                            <h2 style="color: #333;">¡Bienvenida a nuestra comunidad!</h2>
                            <p style="color: #666; line-height: 1.6;">
                                Gracias por suscribirte a nuestro newsletter. Serás la primera en conocer sobre:
                            </p>
                            <ul style="color: #666; line-height: 1.8;">
                                <li>✨ Nuevos productos y colecciones</li>
                                <li>🎁 Ofertas exclusivas para suscriptores</li>
                                <li>💡 Tips de belleza y cuidado de la piel</li>
                                <li>🌿 Novedades sobre ingredientes naturales</li>
                            </ul>
                            <div style="text-align: center; margin-top: 30px;">
                                <a href="{APP_BASE_URL}/coleccion" style="display: inline-block; background: linear-gradient(45deg, #ff9a9e 0%, #fad0c4 99%); color: #1a1a1a; paddingpadding: 15px 40px; text-decoration: none; border-radius: 25px; font-weight: bold;">
                                    Explorar Productos
                                </a>
                            </div>
                        </div>
                        <div class="footer">
                            <p><strong>Blushberry</strong></p>
                            <p style="margin-top: 10px; opacity: 0.8;">© 2025 Blushberry. Todos los derechos reservados.</p>
                        </div>
                    </div>
                </body>
                </html>
                """,
            )
            mail.send(msg)
        except Exception as e:
            print(f"Error enviando email de bienvenida: {e}")

        return jsonify(
            {"success": True, "message": "¡Gracias por suscribirte! 🎉"}
        ), 200

    except Exception as e:
        print(f"Error en newsletter_subscribe: {e}")
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "message": "Error del servidor"}), 500


# ...............................................................


@app.route("/capture-paypal-order/<order_id>", methods=["POST"])
@login_required
@limiter.limit("10 per minute")
def capture_paypal_order(order_id):
    """Captura el pago de PayPal directamente sin redirección"""
    try:
        # Obtener token de acceso
        token_url = f"{app.config['PAYPAL_API_BASE_URL']}/v1/oauth2/token"
        token_response = requests.post(
            token_url,
            headers={"Accept": "application/json"},
            auth=(app.config["PAYPAL_CLIENT_ID"], app.config["PAYPAL_CLIENT_SECRET"]),
            data={"grant_type": "client_credentials"},
        )
        
        if token_response.status_code != 200:
            return jsonify({"success": False, "message": "Error obteniendo token de PayPal"}), 500
        
        access_token = token_response.json()["access_token"]

        # Capturar el pago
        capture_url = f"{app.config['PAYPAL_API_BASE_URL']}/v2/checkout/orders/{order_id}/capture"
        capture_response = requests.post(
            capture_url,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}",
            },
        )

        if capture_response.status_code not in [200, 201]:
            return jsonify({"success": False, "message": f"Error capturando pago: {capture_response.text}"}), 500

        capture_data = capture_response.json()

        if capture_data["status"] == "COMPLETED":
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

            # Actualizar estado de la orden
            payer_id = capture_data.get("payer", {}).get("payer_id", "")
            cursor.execute(
                "UPDATE pedidos SET estado_pedido = 'pagado', paypal_payer_id = %s WHERE paypal_order_id = %s",
                (payer_id, order_id),
            )
            mysql.connection.commit()

            # Obtener datos de la orden para el email
            cursor.execute(
                """
                SELECT p.*, u.correo as email, u.nombre as nombre_usuario
                FROM pedidos p 
                JOIN usuarios u ON p.usuario_id = u.id_usuario 
                WHERE p.paypal_order_id = %s
                """,
                (order_id,),
            )
            order = cursor.fetchone()

            if order:
                # Obtener items de la orden
                cursor.execute(
                    """
                    SELECT dp.*, pr.nombre as nombre_producto
                    FROM detalle_pedidos dp
                    LEFT JOIN productos pr ON dp.producto_id = pr.id
                    WHERE dp.pedido_id = %s
                    """,
                    (order["id"],),
                )
                order_items = cursor.fetchall()

                # Enviar email de confirmación
                try:
                    send_order_confirmation_email(order, order_items, order["email"])
                except Exception as e:
                    print(f"Error enviando email: {e}")

            cursor.close()

            # Limpiar carrito
            if "carrito" in session:
                del session["carrito"]
            session.modified = True

            return jsonify({
                "success": True,
                "message": "Pago completado exitosamente",
                "order_id": order["id"] if order else None
            })
        else:
            return jsonify({"success": False, "message": f"Estado del pago: {capture_data['status']}"}), 400

    except Exception as e:
        print(f"Error capturando pago de PayPal: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500


# ...............................................................


@app.route("/productos/gestionar-oferta/<int:id_producto>", methods=["POST"])
@seller_required
def gestionar_oferta(id_producto):
    """Permite a admin/vendedor crear o actualizar una oferta en un producto"""
    try:
        admin_name = session.get("username")
        rol = session.get("rol")
        
        # Obtener datos del formulario
        descuento = request.form.get("descuento", "0").strip()
        fecha_inicio = request.form.get("fecha_inicio", "").strip()
        fecha_fin = request.form.get("fecha_fin", "").strip()
        
        # Validar descuento
        try:
            descuento_valor = int(descuento)
        except ValueError:
            return jsonify({"success": False, "message": "El descuento debe ser un número entero"}), 400
            
        if descuento_valor < 0 or descuento_valor > 100:
            return jsonify({"success": False, "message": "El descuento debe estar entre 0 y 100"}), 400
        
        # Validar fechas si se proporcionan
        fecha_inicio_dt = None
        fecha_fin_dt = None
        
        if descuento_valor > 0:
            if not fecha_inicio or not fecha_fin:
                return jsonify({"success": False, "message": "Debes especificar fecha de inicio y fin para la oferta"}), 400
            
            try:
                fecha_inicio_dt = datetime.strptime(fecha_inicio, "%Y-%m-%dT%H:%M")
                fecha_fin_dt = datetime.strptime(fecha_fin, "%Y-%m-%dT%H:%M")
            except ValueError:
                return jsonify({"success": False, "message": "Formato de fecha inválido"}), 400
            
            if fecha_fin_dt <= fecha_inicio_dt:
                return jsonify({"success": False, "message": "La fecha de fin debe ser posterior a la fecha de inicio"}), 400
            
            if fecha_inicio_dt < datetime.now():
                return jsonify({"success": False, "message": "La fecha de inicio no puede ser en el pasado"}), 400
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Verificar que el producto existe
        cursor.execute("SELECT * FROM productos WHERE id = %s", (id_producto,))
        producto = cursor.fetchone()
        
        if not producto:
            cursor.close()
            return jsonify({"success": False, "message": "Producto no encontrado"}), 404
        
        # Verificar permisos: vendedor solo puede editar sus propios productos
        if rol == "vendedor":
            cursor.execute(
                "SELECT id_usuario FROM usuarios WHERE nombre_usuario = %s", (admin_name,)
            )
            user = cursor.fetchone()
            if user and producto.get("usuario_id") != user["id_usuario"]:
                cursor.close()
                return jsonify({"success": False, "message": "No tienes permiso para editar este producto"}), 403
        
        # Actualizar oferta
        if descuento_valor == 0:
            # Eliminar oferta
            cursor.execute(
                """
                UPDATE productos 
                SET descuento = 0, fecha_inicio_oferta = NULL, fecha_fin_oferta = NULL
                WHERE id = %s
                """,
                (id_producto,)
            )
        else:
            # Crear o actualizar oferta
            cursor.execute(
                """
                UPDATE productos 
                SET descuento = %s, fecha_inicio_oferta = %s, fecha_fin_oferta = %s
                WHERE id = %s
                """,
                (descuento_valor, fecha_inicio_dt, fecha_fin_dt, id_producto)
            )
        
        mysql.connection.commit()
        cursor.close()
        
        mensaje = "Oferta eliminada" if descuento_valor == 0 else f"Oferta del {descuento_valor}% creada exitosamente"
        return jsonify({"success": True, "message": mensaje}), 200
        
    except Exception as e:
        print(f"Error en gestionar_oferta: {e}")
        import traceback
        traceback.print_exc()
        try:
            mysql.connection.rollback()
        except:
            pass
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500


# ...............................................................


@app.route("/api/productos/ofertas")
def api_productos_ofertas():
    """Obtiene productos en oferta activa (con descuento y dentro del período de oferta)"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Verificar si existen las columnas de ofertas
        cursor.execute("SHOW COLUMNS FROM productos LIKE 'descuento'")
        tiene_descuento = cursor.fetchone() is not None
        
        if tiene_descuento:
            # Obtener ofertas activas (con descuento > 0 y dentro del período válido)
            cursor.execute(
                """
                SELECT p.*, m.nombre as marca_nombre, c.nombre as categoria_nombre, u.nombre_negocio,
                       ROUND(p.precio * (1 - p.descuento / 100), 2) as precio_oferta,
                       p.descuento as descuento_porcentaje
                FROM productos p
                LEFT JOIN marcas m ON p.marca_id = m.id
                LEFT JOIN categorias c ON p.categoria_id = c.id
                LEFT JOIN usuarios u ON p.usuario_id = u.id_usuario
                WHERE p.estado = 'active' 
                  AND p.descuento > 0
                  AND (p.fecha_inicio_oferta IS NULL OR p.fecha_inicio_oferta <= NOW())
                  AND (p.fecha_fin_oferta IS NULL OR p.fecha_fin_oferta >= NOW())
                ORDER BY p.descuento DESC
                LIMIT 6
                """
            )
            productos = cursor.fetchall()
        else:
            # Si no existe la columna, devolver array vacío
            productos = []
        
        cursor.close()
        return jsonify(productos)
        
    except Exception as e:
        print(f"Error en API productos ofertas: {e}")
        import traceback
        traceback.print_exc()
        return jsonify([])


# ...............................................................
if __name__ == "__main__":
    app.run(debug=True)
