# 📋 QUÉ SUBIR A GITHUB

## ❌ NO SUBIR
- `.env` - Credenciales reales
- `db/blushberydb*.sql` - Datos reales
- Backups de base de datos

## ✅ SÍ SUBIR
- Código fuente (main.py, etc.)
- Templates HTML
- CSS y JavaScript
- `db/schema_only.sql` - Solo estructura
- `.env.example` - Sin credenciales
- Documentación
- requirements.txt

## Verificación
```bash
git status
# .env NO debe aparecer
```
