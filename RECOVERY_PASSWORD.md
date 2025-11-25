# 🔐 RECUPERACIÓN DE CONTRASEÑA

## Funcionalidad Implementada

### Sistema Completo
- ✅ Modal de recuperación en index.html
- ✅ Ruta `/recovery` (POST) - Envía email
- ✅ Ruta `/reset_password/<token>` - Restablece contraseña
- ✅ Tokens seguros con expiración de 1 hora
- ✅ Rate limiting: 3 intentos/hora
- ✅ Emails profesionales con diseño Blushberry

### Flujo de Usuario
1. Click en "¿Olvidaste tu contraseña?"
2. Ingresa nombre de usuario
3. Recibe email con enlace
4. Click en enlace
5. Ingresa nueva contraseña
6. Contraseña actualizada

### Seguridad
- Tokens con URLSafeTimedSerializer
- Expiración: 3600 segundos (1 hora)
- Salt: 'password-recovery-salt'
- No reutilizables
