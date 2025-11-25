# 💄 Blushberry - E-commerce de Belleza

Plataforma de comercio electrónico especializada en productos de belleza y cuidado personal, con integración de PayPal, sistema de roles y gestión de inventario.

---

## 🎯 INICIO RÁPIDO

**¿Primera vez aquí?** Lee la [Guía de Inicio Rápido](INICIO_RAPIDO.md) para poner en marcha la aplicación en 5 minutos.

**¿Eres usuario?** Consulta la [Guía de Usuario](GUIA_USUARIO.md) para aprender a usar la plataforma.

---

## ✨ Características

### 🛍️ E-commerce
- Catálogo de productos con filtros por marca y categoría
- Sistema de carrito de compras
- Checkout con integración de PayPal
- Sistema de ofertas y descuentos con fechas programadas
- Validación de stock en tiempo real
- Historial de compras para usuarios

### 👥 Sistema de Usuarios
- Registro y login tradicional
- Autenticación con Google OAuth
- Recuperación de contraseña por email
- Roles: Admin, Vendedor, Usuario
- Permisos granulares por rol

### 🏪 Panel de Vendedores
- Gestión de productos propios
- Historial de ventas
- Estadísticas de ingresos
- Sistema de mensajería con clientes

### 🎨 Diseño
- Interfaz moderna con efectos glass morphism
- Animaciones fluidas con canvas
- Responsive design
- Tema oscuro elegante

### 🔒 Seguridad
- Protección CSRF
- Rate limiting en rutas críticas
- Validación de archivos con verificación de contenido
- Tokens seguros para recuperación de contraseña
- Consultas parametrizadas (prevención SQL Injection)

### 📧 Sistema de Emails
- Confirmación de pedidos
- Recuperación de contraseña
- Notificaciones de mensajes
- Diseño profesional HTML

## 🚀 Tecnologías

### Backend
- **Flask** - Framework web
- **MySQL** - Base de datos
- **Flask-Mail** - Envío de emails
- **Flask-WTF** - Protección CSRF
- **Flask-Limiter** - Rate limiting
- **itsdangerous** - Tokens seguros

### Frontend
- **Tailwind CSS** - Estilos
- **SweetAlert2** - Alertas elegantes
- **Flatpickr** - Selector de fechas
- **Vanilla JavaScript** - Interactividad

### Integraciones
- **PayPal API** - Procesamiento de pagos
- **Google OAuth** - Autenticación social
- **reCAPTCHA** - Protección anti-bot

## 📦 Instalación

### Requisitos Previos
- Python 3.8+
- MySQL 5.7+
- pip

### 1. Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/blushberry-ecommerce.git
cd blushberry-ecommerce
```

### 2. Crear entorno virtual
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# Editar .env con tus credenciales
```

### 5. Configurar base de datos
```bash
# Crear base de datos
mysql -u root -p
CREATE DATABASE blushberydb;
exit;

# Importar estructura
mysql -u root -p blushberydb < db/blushberydb.sql
```

### 6. Ejecutar la aplicación
```bash
python main.py
```

La aplicación estará disponible en `http://localhost:5000`

## ⚙️ Configuración

### Variables de Entorno (.env)

```env
# Flask
FLASK_SECRET_KEY=tu_clave_secreta_aqui

# Base de Datos
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=tu_password
MYSQL_DB=blushberydb

# Email (Gmail)
MAIL_USERNAME=tu_email@gmail.com
MAIL_PASSWORD=tu_app_password

# Google OAuth
GOOGLE_CLIENT_ID=tu_client_id
GOOGLE_CLIENT_SECRET=tu_client_secret

# PayPal
PAYPAL_CLIENT_ID=tu_paypal_client_id
PAYPAL_CLIENT_SECRET=tu_paypal_client_secret

# reCAPTCHA
RECAPTCHA_SITE_KEY=tu_site_key
RECAPTCHA_SECRET_KEY=tu_secret_key
```

### Obtener Credenciales

#### Gmail App Password
1. Ir a [Google Account Security](https://myaccount.google.com/security)
2. Habilitar verificación en 2 pasos
3. Generar App Password para "Mail"

#### Google OAuth
1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear proyecto
3. Habilitar Google+ API
4. Crear credenciales OAuth 2.0

#### PayPal
1. Ir a [PayPal Developer](https://developer.paypal.com/)
2. Crear app en Sandbox
3. Copiar Client ID y Secret

#### reCAPTCHA
1. Ir a [reCAPTCHA Admin](https://www.google.com/recaptcha/admin)
2. Registrar sitio (v2 Checkbox)
3. Copiar Site Key y Secret Key

## 📚 Documentación

### 📑 [Índice Completo de Documentación](INDICE_DOCUMENTACION.md)
**Ver todos los documentos disponibles organizados por categoría**

### Para Usuarios
- [📖 Guía de Usuario](GUIA_USUARIO.md) - Cómo usar la plataforma

### Para Desarrolladores
- [🚀 Inicio Rápido](INICIO_RAPIDO.md) - Configuración en 5 minutos
- [🔒 Correcciones de Seguridad](CORRECCIONES_SEGURIDAD.md)
- [🔐 Recuperación de Contraseña](RECOVERY_PASSWORD.md)
- [🛡️ Seguridad General](README_SEGURIDAD.md)
- [✅ Checklist GitHub](CHECKLIST_GITHUB.md)
- [📋 Qué Subir a GitHub](QUE_SUBIR_A_GITHUB.md)
- [📊 Resumen Final](RESUMEN_FINAL.md)

## 🗂️ Estructura del Proyecto

```
blushberry/
├── db/                      # Scripts SQL
├── static/
│   ├── css/                # Estilos
│   ├── js/                 # JavaScript
│   ├── carousel/           # Imágenes del carrusel
│   └── productos/          # Imágenes de productos
├── templates/              # Templates HTML
├── .env.example           # Ejemplo de variables de entorno
├── .gitignore            # Archivos ignorados por Git
├── main.py               # Aplicación principal
├── requirements.txt      # Dependencias Python
└── README.md            # Este archivo
```

## 👥 Roles y Permisos

### Usuario
- Ver productos
- Agregar al carrito
- Realizar compras
- Ver historial de compras
- Enviar mensajes

### Vendedor
- Todo lo de Usuario
- Agregar/editar/eliminar sus productos
- Ver sus ventas
- Gestionar ofertas
- Responder mensajes

### Admin
- Todo lo de Vendedor
- Gestionar todos los productos
- Ver todas las ventas
- Gestionar carrusel
- Gestionar contenido
- Acceso completo

## 🔐 Seguridad

### Implementado
- ✅ Protección CSRF en todos los formularios
- ✅ Rate limiting (login: 5/min, registro: 3/min)
- ✅ Validación de archivos (tipo MIME + contenido)
- ✅ Validación de stock antes de checkout
- ✅ Tokens seguros con expiración
- ✅ Consultas parametrizadas
- ✅ Sanitización de inputs

### Recomendaciones Futuras
- ⚠️ Migrar de SHA-256 a bcrypt para contraseñas
- ⚠️ Implementar HTTPS en producción
- ⚠️ Usar Redis para rate limiting
- ⚠️ Implementar 2FA para admins

## 🧪 Testing

```bash
# Probar login
# Usuario: admin / Password: (tu password)

# Probar registro
# Completar formulario con datos válidos

# Probar recuperación
# Click en "¿Olvidaste tu contraseña?"
```

## 📝 Licencia

Este proyecto es privado y confidencial.

## 👨‍💻 Autor

Desarrollado con ❤️ para Blushberry

## 🤝 Contribuir

Este es un proyecto privado. Para contribuir, contacta al administrador.

## 📞 Soporte

Para soporte o preguntas, contacta a: support@blushberry.com

---

**Nota:** Este proyecto está en desarrollo activo. Algunas características pueden cambiar.
