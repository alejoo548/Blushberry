# 🚀 INICIO RÁPIDO - BLUSHBERRY

Guía rápida para poner en marcha Blushberry en 5 minutos.

---

## 📋 REQUISITOS PREVIOS

- ✅ Python 3.8 o superior
- ✅ MySQL 5.7 o superior
- ✅ Conexión a Internet

---

## ⚡ INSTALACIÓN RÁPIDA

### 1. Clonar el Repositorio
```bash
git clone https://github.com/TU_USUARIO/blushberry.git
cd blushberry
```

### 2. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar Base de Datos

#### Crear la base de datos:
```bash
mysql -u root -p
```

```sql
CREATE DATABASE blushberydb;
exit;
```

#### Importar estructura:
```bash
mysql -u root -p blushberydb < db/schema_only.sql
```

### 4. Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
cp .env.example .env
```

**Editar `.env` con tus credenciales:**
```env
FLASK_SECRET_KEY=tu_clave_secreta_aqui

MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=tu_password
MYSQL_DB=blushberydb

MAIL_USERNAME=tu_email@gmail.com
MAIL_PASSWORD=tu_app_password

# ... resto de configuración
```

### 5. Ejecutar la Aplicación

```bash
python main.py
```

### 6. Abrir en el Navegador

```
http://localhost:5000
```

---

## 🎯 PRIMEROS PASOS

### Crear Cuenta de Administrador

1. Registra una cuenta normal
2. En la base de datos, cambia el rol a 'admin':

```sql
UPDATE usuarios 
SET rol = 'admin' 
WHERE nombre_usuario = 'tu_usuario';
```

3. Cierra sesión y vuelve a iniciar sesión

---

## 📝 CONFIGURACIÓN OPCIONAL

### Gmail App Password

1. Ve a [Google Account Security](https://myaccount.google.com/security)
2. Habilita verificación en 2 pasos
3. Genera App Password para "Mail"
4. Copia el password a `.env`

### Google OAuth

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un proyecto
3. Habilita Google+ API
4. Crea credenciales OAuth 2.0
5. Copia Client ID y Secret a `.env`

### PayPal Sandbox

1. Ve a [PayPal Developer](https://developer.paypal.com/)
2. Crea una app en Sandbox
3. Copia Client ID y Secret a `.env`

### reCAPTCHA

1. Ve a [reCAPTCHA Admin](https://www.google.com/recaptcha/admin)
2. Registra un sitio (v2 Checkbox)
3. Copia Site Key y Secret Key a `.env`

---

## 🧪 PROBAR LA APLICACIÓN

### 1. Registro
- Crea una cuenta de usuario
- Verifica que recibas el email de bienvenida (si configuraste Gmail)

### 2. Login
- Inicia sesión con tu cuenta
- Prueba login con Google (si configuraste OAuth)

### 3. Productos
- Como admin, agrega algunos productos
- Prueba agregar al carrito
- Prueba el checkout (usa PayPal Sandbox)

### 4. Recuperación de Contraseña
- Cierra sesión
- Click en "¿Olvidaste tu contraseña?"
- Verifica que recibas el email

---

## 🐛 SOLUCIÓN DE PROBLEMAS

### Error: "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### Error: "Access denied for user"
Verifica las credenciales de MySQL en `.env`

### Error: "Can't connect to MySQL server"
Asegúrate de que MySQL esté corriendo:
```bash
# Windows
net start MySQL

# Linux/Mac
sudo service mysql start
```

### Error: "CSRF token missing"
El CSRF está deshabilitado por defecto. Si lo habilitaste, asegúrate de agregar tokens en los formularios.

### No recibo emails
Verifica:
- Gmail App Password correcto en `.env`
- Verificación en 2 pasos habilitada en Google
- Revisa la carpeta de spam

---

## 📚 DOCUMENTACIÓN COMPLETA

- [📖 Guía de Usuario](GUIA_USUARIO.md) - Para usuarios finales
- [📘 README](README.md) - Documentación técnica completa
- [🔒 Seguridad](CORRECCIONES_SEGURIDAD.md) - Medidas de seguridad

---

## 🎉 ¡LISTO!

Tu aplicación Blushberry está corriendo. Ahora puedes:

- ✅ Registrar usuarios
- ✅ Agregar productos
- ✅ Realizar compras
- ✅ Gestionar ventas

**¡Disfruta tu e-commerce!** 💄✨

---

## 📞 AYUDA

¿Problemas? Revisa:
1. Los logs en la terminal
2. La documentación completa
3. Los archivos de configuración

**¿Aún necesitas ayuda?** Abre un issue en GitHub.
