# Función para enviar email de confirmación de orden (PayPal)
def send_order_confirmation_email(order, order_items, user_email):
    """Envía email de confirmación cuando se completa una orden con PayPal"""
    try:
        email_html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
body{{font-family:Arial,sans-serif;background:#f4f4f4;margin:0;padding:0}}
.email-container{{max-width:600px;margin:20px auto;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 4px 6px rgba(0,0,0,.1)}}
.header{{background:linear-gradient(135deg,#D43F54 0%,#b8354a 100%);color:#fff;padding:30px;text-align:center}}
.header h1{{margin:0;font-size:28px}}.header p{{margin:10px 0 0;font-size:16px;opacity:.9}}
.content{{padding:30px}}
.success-badge{{background:#28a745;color:#fff;padding:8px 16px;border-radius:20px;display:inline-block;margin-bottom:20px;font-weight:700}}
.order-info{{background:#f8f9fa;border-left:4px solid #D43F54;padding:15px;margin:20px 0;border-radius:5px}}
.order-info-row{{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #dee2e6}}
.order-info-row:last-child{{border-bottom:none}}.label{{font-weight:600;color:#555}}.value{{color:#333}}
.items-table{{width:100%;border-collapse:collapse;margin:20px 0}}
.items-table th{{background:#D43F54;color:#fff;padding:12px;text-align:left}}
.items-table td{{padding:12px;border-bottom:1px solid #dee2e6}}
.total-section{{background:#D43F54;color:#fff;padding:20px;border-radius:8px;margin-top:20px;text-align:right}}
.total-label{{font-size:18px;font-weight:700}}.total-amount{{font-size:28px;font-weight:700;margin-top:5px}}
.footer{{background:#2d2d2d;color:#fff;padding:20px;text-align:center;font-size:14px}}.footer p{{margin:5px 0}}
.divider{{height:1px;background:#dee2e6;margin:20px 0}}
</style></head><body><div class="email-container">
<div class="header"><h1>💄 Blushberry</h1><p>Confirmación de Pedido</p></div>
<div class="content"><div style="text-align:center">
<span class="success-badge">✓ PEDIDO CONFIRMADO</span>
<h2 style="color:#333;margin-top:10px">¡Gracias por tu compra!</h2>
<p style="color:#666">Tu pago ha sido procesado exitosamente.</p></div>
<div class="order-info">
<div class="order-info-row"><span class="label">Número de Orden:</span><span class="value">#{order['id']}</span></div>
<div class="order-info-row"><span class="label">ID de Transacción:</span><span class="value">{order['paypal_order_id'][:20]}...</span></div>
<div class="order-info-row"><span class="label">Fecha:</span><span class="value">{order['fecha_creacion'].strftime('%d de %B, %Y a las %I:%M %p')}</span></div>
<div class="order-info-row"><span class="label">Método de Pago:</span><span class="value">PayPal</span></div>
</div><div class="divider"></div>
<h3 style="color:#333">Detalles del Pedido</h3><table class="items-table"><thead><tr>
<th>Producto</th><th style="text-align:center">Cant.</th><th style="text-align:right">Precio</th><th style="text-align:right">Subtotal</th>
</tr></thead><tbody>"""

        for item in order_items:
            email_html += f"""<tr><td>{item['nombre']}</td><td style="text-align:center">{item['cantidad']}</td>
<td style="text-align:right">${float(item['precio_unitario']):.2f}</td>
<td style="text-align:right">${float(item['subtotal']):.2f}</td></tr>"""

        email_html += f"""</tbody></table>
<div class="total-section"><div class="total-label">TOTAL PAGADO</div>
<div class="total-amount">${float(order['total']):.2f}</div></div>
<div style="text-align:center;margin-top:30px">
<p style="color:#666">¿Necesitas ayuda? Contáctanos en <a href="mailto:support@blushberry.com" style="color:#D43F54">support@blushberry.com</a></p>
</div></div>
<div class="footer"><p><strong>Blushberry</strong></p>
<p>Tu tienda de belleza en línea</p>
<p style="margin-top:15px;opacity:.8">© 2025 Blushberry. Todos los derechos reservados.</p>
</div></div></body></html>"""

        msg = Message(
            subject=f'Confirmación de Pedido #{order["id"]} - Blushberry',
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
        print(f"❌ ACCIÓN RECOMENDADA: Enviar factura manualmente a este email")
        print(f"{'='*60}\n")
        import traceback

        traceback.print_exc()
        return True  # Retornamos True para que no falle la orden completa
