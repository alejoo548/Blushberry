# 🛡️ SEGURIDAD GENERAL

## Medidas Implementadas

### Autenticación
- Hashing de contraseñas (SHA-256)
- Sesiones seguras con Flask
- Google OAuth integrado

### Validación
- Validación de inputs con regex
- Validación de archivos (contenido real)
- Validación de stock en checkout
- reCAPTCHA en registro

### Protección
- Rate Limiting en rutas críticas
- Consultas parametrizadas (SQL Injection prevention)
- Tokens seguros para recuperación

### Recomendaciones Futuras
- Migrar a bcrypt para contraseñas
- Habilitar CSRF Protection
- Implementar HTTPS en producción
- Usar Redis para rate limiting
