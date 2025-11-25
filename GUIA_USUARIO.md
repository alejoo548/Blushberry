# 👤 GUÍA DE USUARIO - BLUSHBERRY

Bienvenida a **Blushberry**, tu plataforma de e-commerce de productos de belleza. Esta guía te ayudará a usar todas las funcionalidades de la plataforma.

---

## 📋 TABLA DE CONTENIDOS

1. [Registro e Inicio de Sesión](#registro-e-inicio-de-sesión)
2. [Navegación](#navegación)
3. [Comprar Productos](#comprar-productos)
4. [Gestión de Cuenta](#gestión-de-cuenta)
5. [Panel de Vendedor](#panel-de-vendedor)
6. [Panel de Administrador](#panel-de-administrador)
7. [Preguntas Frecuentes](#preguntas-frecuentes)

---

## 🔐 REGISTRO E INICIO DE SESIÓN

### Crear una Cuenta

1. **Accede a la página principal:** http://localhost:5000
2. **Click en "Sign Up"** en la esquina superior derecha
3. **Completa el formulario:**
   - Nombre y Apellido
   - Fecha de Nacimiento (debes tener al menos 13 años)
   - Usuario (único, 25 caracteres máximo)
   - Email (único)
   - Contraseña (mínimo 8 caracteres, debe incluir mayúscula, minúscula y número)
   - Confirmar contraseña
4. **Completa el reCAPTCHA**
5. **Click en "Crear Cuenta"**

✅ **¡Listo!** Ya puedes iniciar sesión.

### Iniciar Sesión

#### Opción 1: Login Normal
1. Click en **"Log In"**
2. Ingresa tu **usuario** y **contraseña**
3. Click en **"Ingresar"**

#### Opción 2: Login con Google
1. Click en **"Sign in with Google"**
2. Selecciona tu cuenta de Google
3. Autoriza el acceso

### ¿Olvidaste tu Contraseña?

1. Click en **"Log In"**
2. Click en **"¿Olvidaste tu contraseña?"**
3. Ingresa tu **nombre de usuario**
4. Click en **"Enviar Enlace"**
5. **Revisa tu email** (puede tardar unos minutos)
6. Click en el **enlace del email**
7. Ingresa tu **nueva contraseña** (2 veces)
8. Click en **"Actualizar Contraseña"**

⚠️ **Nota:** El enlace expira en 1 hora por seguridad.

---

## 🧭 NAVEGACIÓN

### Menú Principal

- **Catálogo:** Ver todos los productos disponibles
- **Nuevas Entradas:** Productos recién agregados
- **Ofertas:** Productos con descuento

### Menú de Usuario (cuando estás logueado)

- **Hola, [tu nombre]** → Menú desplegable:
  - 📦 **Mis Compras:** Historial de pedidos
  - 💬 **Contacto:** Enviar mensajes
  - **Salir:** Cerrar sesión

### Carrito de Compras

- **Icono del carrito** (esquina superior derecha)
- Muestra el **número de productos** agregados
- Click para ver/editar tu carrito

---

## 🛍️ COMPRAR PRODUCTOS

### 1. Explorar Productos

#### Ver Catálogo Completo
- Click en **"Catálogo"** en el menú
- Navega por **marcas** o **categorías**

#### Buscar por Marca
- En la página de **Colección**
- Click en una **marca** para ver sus productos

#### Ver Ofertas
- Scroll hasta la sección **"Ofertas"** en la página principal
- Productos con descuento tienen un **badge rojo** con el porcentaje

### 2. Agregar al Carrito

1. **Encuentra el producto** que te gusta
2. Click en **"Agregar al Carrito"**
3. Selecciona la **cantidad** (si aplica)
4. Verás una **confirmación** en pantalla
5. El **contador del carrito** se actualiza

### 3. Ver tu Carrito

1. Click en el **icono del carrito**
2. Verás:
   - Productos agregados
   - Cantidad de cada uno
   - Precio unitario
   - Subtotal
   - **Total a pagar**

### 4. Modificar Carrito

- **Cambiar cantidad:** Usa los botones +/-
- **Eliminar producto:** Click en el icono de basura
- **Vaciar carrito:** Click en "Vaciar Carrito"

### 5. Realizar Compra

1. **Revisa tu carrito**
2. Click en **"Proceder al Pago"**
3. Serás redirigido a **PayPal**
4. **Inicia sesión en PayPal** (o paga como invitado)
5. **Confirma el pago**
6. Serás redirigido de vuelta a Blushberry
7. Verás la **confirmación de tu pedido**
8. Recibirás un **email de confirmación**

⚠️ **Importante:** 
- Debes estar **logueado** para comprar
- Verifica que haya **stock disponible**
- El pago se procesa a través de **PayPal** (seguro)

### 6. Cancelar un Pedido

Puedes cancelar un pedido **dentro de las 5 horas** después de comprarlo:

1. Ve a **"Mis Compras"**
2. Encuentra el pedido
3. Click en **"Cancelar Pedido"**
4. Confirma la cancelación

⏰ **Nota:** Después de 5 horas, no podrás cancelar.

---

## 👤 GESTIÓN DE CUENTA

### Ver Historial de Compras

1. Click en tu nombre (menú superior)
2. Selecciona **"📦 Mis Compras"**
3. Verás:
   - Todos tus pedidos
   - Estado de cada pedido
   - Productos comprados
   - Total pagado
   - Fecha de compra

### Estados de Pedido

- 🟡 **Pendiente:** Esperando pago
- 🟢 **Pagado:** Pago confirmado
- 📦 **Enviado:** En camino
- ✅ **Entregado:** Recibido
- ❌ **Cancelado:** Pedido cancelado

### Contactar Soporte

#### Contactar al Administrador
1. Click en **"💬 Contacto"**
2. Selecciona **"Contactar Admin"**
3. Completa el formulario:
   - Tu nombre
   - Tu email
   - Asunto
   - Mensaje
4. Click en **"Enviar"**

#### Contactar a un Vendedor
1. Ve a **"Mis Compras"**
2. Encuentra un pedido con productos del vendedor
3. Click en **"💬 Contacto"**
4. Selecciona **"Contactar Vendedor"**
5. Selecciona el **pedido relacionado**
6. Escribe tu mensaje
7. Click en **"Enviar"**

---

## 🏪 PANEL DE VENDEDOR

Si eres **vendedor**, tienes acceso a funcionalidades adicionales.

### Configuración Inicial

1. **Primer inicio de sesión:**
   - Se te pedirá el **nombre de tu negocio**
   - Ingresa el nombre
   - Click en **"Guardar"**

### Dashboard de Vendedor

Accede a: `/seller/dashboard`

**Estadísticas que verás:**
- 📦 Total de productos
- 💰 Ingresos totales
- 📊 Ventas pagadas
- ⚠️ Productos con stock bajo

### Gestionar Productos

#### Agregar Producto

1. Ve a **"Productos"** en el menú
2. Click en **"Agregar Producto"**
3. Completa el formulario:
   - **Nombre** (máx 100 caracteres)
   - **Descripción** (máx 500 caracteres)
   - **Precio** (máx $10,000)
   - **Stock** (cantidad disponible)
   - **Marca** (selecciona una)
   - **Categoría** (selecciona una)
   - **Imagen** (JPG, PNG o GIF)
   - **Estado** (Activo/Inactivo)
4. Click en **"Agregar Producto"**

#### Editar Producto

1. En la lista de productos
2. Click en **"Editar"** (icono de lápiz)
3. Modifica los campos necesarios
4. Click en **"Guardar Cambios"**

#### Eliminar Producto

1. En la lista de productos
2. Click en **"Eliminar"** (icono de basura)
3. Confirma la eliminación

⚠️ **Nota:** Solo puedes editar/eliminar tus propios productos.

### Gestionar Ofertas

#### Crear Oferta

1. En la lista de productos
2. Click en **"Gestionar Oferta"**
3. Ingresa:
   - **Descuento** (0-100%)
   - **Fecha de inicio**
   - **Fecha de fin**
4. Click en **"Guardar Oferta"**

#### Eliminar Oferta

1. Click en **"Gestionar Oferta"**
2. Pon el descuento en **0%**
3. Click en **"Guardar"**

### Ver Ventas

1. Ve a **"Historial de Ventas"**
2. Verás:
   - Pedidos que incluyen tus productos
   - Cliente que compró
   - Productos vendidos
   - Total de tu parte
   - Estado del pedido

### Responder Mensajes

1. Ve a **"Mensajes"**
2. Verás mensajes de clientes
3. Click en **"Responder"**
4. Escribe tu respuesta
5. Click en **"Enviar Respuesta"**
6. El cliente recibirá un **email** con tu respuesta

---

## 👑 PANEL DE ADMINISTRADOR

Si eres **administrador**, tienes acceso completo a la plataforma.

### Dashboard de Admin

Accede a: `/dashboard`

**Estadísticas:**
- 📊 Total de pedidos
- 💰 Ventas totales
- 👥 Total de clientes
- ⚠️ Productos con stock bajo
- 📦 Pedidos recientes

### Gestionar Carrusel

El carrusel es el **slider de imágenes** en la página principal.

#### Agregar Slide

1. Ve a **"Carrusel"**
2. Completa el formulario:
   - **Título** (máx 100 caracteres)
   - **Subtítulo** (máx 200 caracteres)
   - **Imagen** (JPG, PNG o GIF)
3. Click en **"Agregar Slide"**

#### Editar Slide

1. En la lista de slides
2. Click en **"Editar"**
3. Modifica los campos
4. Opcionalmente cambia la imagen
5. Click en **"Guardar Cambios"**

#### Eliminar Slide

1. Click en **"Eliminar"**
2. Confirma la eliminación

### Gestionar Contenido

Edita los textos de la página principal.

#### Editar Sección

1. Ve a **"Contenido"**
2. Selecciona la **sección** a editar
3. Modifica:
   - **Título**
   - **Subtítulo**
   - **Descripción**
4. Click en **"Guardar"**

**Secciones disponibles:**
- Hero (banner principal)
- Colección
- Nuevas Entradas
- Ofertas

### Gestionar Todos los Productos

Como admin, puedes:
- Ver **todos los productos** (de todos los vendedores)
- **Editar** cualquier producto
- **Eliminar** cualquier producto
- Ver qué vendedor creó cada producto

### Ver Todas las Ventas

1. Ve a **"Historial de Ventas"**
2. Verás:
   - Todos los pedidos de la plataforma
   - Detalles completos
   - Productos de cada pedido
   - Vendedor de cada producto
   - Estadísticas generales

### Descargar Reporte PDF

1. En **"Historial de Ventas"**
2. Click en **"Descargar Reporte PDF"**
3. Se generará un PDF con:
   - Estadísticas generales
   - Top 5 productos más vendidos
   - Ventas mensuales (últimos 6 meses)
   - Top vendedores

### Gestionar Mensajes

1. Ve a **"Mensajes"**
2. Verás **todos los mensajes** (admin y vendedores)
3. Puedes:
   - **Responder** mensajes
   - **Cerrar** conversaciones
   - **Eliminar** mensajes

---

## ❓ PREGUNTAS FRECUENTES

### Compras

**¿Puedo comprar sin registrarme?**
No, debes crear una cuenta para realizar compras.

**¿Qué métodos de pago aceptan?**
Actualmente solo PayPal (tarjetas de crédito/débito a través de PayPal).

**¿Puedo cancelar mi pedido?**
Sí, dentro de las 5 horas después de la compra.

**¿Cuándo recibiré mi pedido?**
Los tiempos de envío dependen del vendedor. Contacta al vendedor para más información.

**¿Recibiré confirmación de mi compra?**
Sí, recibirás un email de confirmación con los detalles de tu pedido.

### Cuenta

**¿Puedo cambiar mi contraseña?**
Sí, usa la opción "¿Olvidaste tu contraseña?" para restablecerla.

**¿Puedo cambiar mi email?**
Actualmente no. Contacta al administrador si necesitas cambiar tu email.

**¿Cómo elimino mi cuenta?**
Contacta al administrador para solicitar la eliminación de tu cuenta.

### Productos

**¿Cómo sé si hay stock disponible?**
El sistema valida el stock automáticamente al hacer checkout. Si no hay stock, recibirás un mensaje de error.

**¿Los precios incluyen envío?**
Los precios mostrados son del producto. El envío se coordina directamente con el vendedor.

**¿Puedo devolver un producto?**
Las políticas de devolución dependen de cada vendedor. Contacta al vendedor para más información.

### Vendedores

**¿Cómo me convierto en vendedor?**
Contacta al administrador para solicitar una cuenta de vendedor.

**¿Cuántos productos puedo agregar?**
No hay límite de productos.

**¿Puedo editar productos de otros vendedores?**
No, solo puedes editar tus propios productos.

**¿Cómo recibo el pago de mis ventas?**
Los pagos se procesan a través de PayPal. Contacta al administrador para configurar tu cuenta de pagos.

### Seguridad

**¿Es seguro comprar aquí?**
Sí, usamos PayPal para procesar pagos de forma segura. No almacenamos información de tarjetas.

**¿Mis datos están protegidos?**
Sí, implementamos medidas de seguridad para proteger tu información.

**¿Qué hago si olvidé mi contraseña?**
Usa la opción "¿Olvidaste tu contraseña?" en el login.

### Técnico

**¿Qué navegadores son compatibles?**
Chrome, Firefox, Safari, Edge (versiones recientes).

**¿Funciona en móviles?**
Sí, el sitio es responsive y funciona en dispositivos móviles.

**¿Por qué no puedo iniciar sesión?**
- Verifica tu usuario y contraseña
- Si usaste Google para registrarte, usa "Sign in with Google"
- Si olvidaste tu contraseña, usa la opción de recuperación

---

## 📞 SOPORTE

### ¿Necesitas Ayuda?

**Contacto:**
- 💬 Usa el formulario de contacto en la plataforma
- 📧 Email: support@blushberry.com

**Horario de Atención:**
- Lunes a Viernes: 9:00 AM - 6:00 PM
- Sábados: 10:00 AM - 2:00 PM
- Domingos: Cerrado

---

## 🎉 ¡DISFRUTA TU EXPERIENCIA EN BLUSHBERRY!

Gracias por elegir Blushberry para tus productos de belleza. Si tienes alguna pregunta o sugerencia, no dudes en contactarnos.

**¡Felices compras!** 💄✨

---

**Última actualización:** Noviembre 2025  
**Versión:** 1.0
