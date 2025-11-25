# RUTAS DE PAYPAL PARA BLUSHBERRY
# Copia estas rutas al final de tu main.py (antes del if __name__)


@app.route("/create-paypal-order", methods=["POST"])
@login_required
def create_paypal_order():
    """Crea una orden de PayPal con los productos del carrito"""
    try:
        if "carrito" not in session or not session["carrito"]:
            return jsonify({"success": False, "message": "El carrito está vacío"}), 400

        product_ids = list(session["carrito"].keys())
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        # Obtener información de los productos
        placeholders = ",".join(["%s"] * len(product_ids))
        cursor.execute(
            f"SELECT id, nombre, precio FROM productos WHERE id IN ({placeholders})",
            product_ids,
        )
        productos_data = cursor.fetchall()

        productos_dict = {str(p["id"]): p for p in productos_data}
        total = 0.0
        items_for_paypal = []

        # Construir items para PayPal
        for product_id, quantity in session["carrito"].items():
            if product_id in productos_dict:
                producto = productos_dict[product_id]
                precio = float(producto["precio"])
                subtotal = precio * quantity
                total += subtotal

                items_for_paypal.append(
                    {
                        "name": producto["nombre"][:127],
                        "unit_amount": {
                            "currency_code": "USD",
                            "value": f"{precio:.2f}",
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
                "return_url": url_for("paypal_success", _external=True),
                "cancel_url": url_for("paypal_cancel", _external=True),
                "brand_name": "Blushberry",
                "user_action": "PAY_NOW",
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

        # Guardar detalles de la orden
        for product_id, quantity in session["carrito"].items():
            if product_id in productos_dict:
                producto = productos_dict[product_id]
                precio = float(producto["precio"])
                subtotal = precio * quantity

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
                        precio,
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


@app.route("/paypal-success")
@login_required
def paypal_success():
    """Procesa el pago exitoso de PayPal"""
    try:
        paypal_order_id = request.args.get("token")
        payer_id = request.args.get("PayerID")

        if not paypal_order_id:
            flash("Orden de PayPal inválida.", "danger")
            return redirect(url_for("home"))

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

        if capture_response.status_code != 201:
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
                "SELECT * FROM detalle_pedidos WHERE pedido_id = %s", (order["id"],)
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

            flash("¡Pago exitoso! Tu pedido ha sido procesado.", "success")
            return redirect(url_for("order_confirmation", order_id=paypal_order_id))
        else:
            raise Exception("Pago no completado")

    except Exception as e:
        print(f"❌ Error procesando éxito de PayPal: {e}")
        import traceback

        traceback.print_exc()
        flash("Hubo un error procesando tu pago.", "danger")
        return redirect(url_for("home"))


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


@app.route("/order-confirmation/<order_id>")
@login_required
def order_confirmation(order_id):
    """Muestra la confirmación de la orden"""
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            "SELECT p.*, u.nombre_usuario as username, u.correo as email FROM pedidos p JOIN usuarios u ON p.usuario_id = u.id_usuario WHERE p.paypal_order_id = %s AND u.nombre_usuario = %s",
            (order_id, session["username"]),
        )
        order = cursor.fetchone()

        if not order:
            flash("Orden no encontrada.", "danger")
            return redirect(url_for("home"))

        cursor.execute(
            "SELECT d.*, p.imagen_url as imagen FROM detalle_pedidos d LEFT JOIN productos p ON d.producto_id = p.id WHERE d.pedido_id = %s",
            (order["id"],),
        )
        order_items = cursor.fetchall()
        cursor.close()

        return render_template(
            "order_confirmation.html", order=order, order_items=order_items
        )
    except Exception as e:
        print(f"Error cargando confirmación de orden: {e}")
        import traceback

        traceback.print_exc()
        flash("Error cargando detalles de la orden.", "danger")
        return redirect(url_for("home"))
