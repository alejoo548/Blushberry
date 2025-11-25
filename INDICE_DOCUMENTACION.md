# 📚 ÍNDICE DE DOCUMENTACIÓN - BLUSHBERRY

Guía completa de toda la documentación disponible en el proyecto.

---

## 🎯 PARA EMPEZAR

### 🚀 [INICIO_RAPIDO.md](INICIO_RAPIDO.md)
**Para:** Desarrolladores nuevos  
**Contenido:** Instalación y configuración en 5 minutos  
**Cuándo usar:** Primera vez configurando el proyecto

### 📖 [GUIA_USUARIO.md](GUIA_USUARIO.md)
**Para:** Usuarios finales (compradores, vendedores, admins)  
**Contenido:** Cómo usar todas las funcionalidades de la plataforma  
**Cuándo usar:** Aprender a usar Blushberry como usuario

---

## 📘 DOCUMENTACIÓN TÉCNICA

### 📄 [README.md](README.md)
**Para:** Desarrolladores  
**Contenido:** 
- Descripción del proyecto
- Características completas
- Tecnologías utilizadas
- Instalación detallada
- Configuración
- Estructura del proyecto
- Roles y permisos

**Cuándo usar:** Entender el proyecto completo

---

## 🔒 SEGURIDAD

### 🛡️ [CORRECCIONES_SEGURIDAD.md](CORRECCIONES_SEGURIDAD.md)
**Para:** Desarrolladores  
**Contenido:**
- Correcciones de seguridad aplicadas
- Rate Limiting
- Validación de archivos
- Validación de stock
- CSRF Protection (deshabilitado)
- Instrucciones de implementación

**Cuándo usar:** Entender las medidas de seguridad implementadas

### 🔐 [RECOVERY_PASSWORD.md](RECOVERY_PASSWORD.md)
**Para:** Desarrolladores  
**Contenido:**
- Sistema de recuperación de contraseña
- Generación de tokens
- Envío de emails
- Flujo completo
- Seguridad del sistema

**Cuándo usar:** Entender cómo funciona la recuperación de contraseña

### 🛡️ [README_SEGURIDAD.md](README_SEGURIDAD.md)
**Para:** Desarrolladores  
**Contenido:**
- Medidas de seguridad generales
- Recomendaciones
- Mejores prácticas

**Cuándo usar:** Revisar seguridad general del proyecto

---

## 🐙 GITHUB

### ✅ [CHECKLIST_GITHUB.md](CHECKLIST_GITHUB.md)
**Para:** Desarrolladores  
**Contenido:**
- Checklist completo antes de subir a GitHub
- Verificación de archivos sensibles
- Comandos de Git
- Verificación post-subida

**Cuándo usar:** Antes de hacer el primer push a GitHub

### 📋 [QUE_SUBIR_A_GITHUB.md](QUE_SUBIR_A_GITHUB.md)
**Para:** Desarrolladores  
**Contenido:**
- Qué archivos subir
- Qué archivos NO subir
- Problemas encontrados
- Soluciones
- Recomendaciones

**Cuándo usar:** Decidir qué incluir en el repositorio

### 🔍 [verificar_antes_subir.bat](verificar_antes_subir.bat)
**Para:** Desarrolladores (Windows)  
**Contenido:** Script de verificación automática  
**Cuándo usar:** Antes de cada push a GitHub

---

## 📊 RESÚMENES

### 📊 [RESUMEN_FINAL.md](RESUMEN_FINAL.md)
**Para:** Todos  
**Contenido:**
- Estado del proyecto
- Funcionalidades implementadas
- Tecnologías usadas
- Configuración actual
- Notas importantes
- Plan de acción
- Estadísticas del proyecto

**Cuándo usar:** Obtener una visión general completa del proyecto

### 📝 [INDICE_DOCUMENTACION.md](INDICE_DOCUMENTACION.md)
**Para:** Todos  
**Contenido:** Este archivo - índice de toda la documentación  
**Cuándo usar:** Encontrar la documentación que necesitas

---

## 🗄️ BASE DE DATOS

### 📊 [db/schema_only.sql](db/schema_only.sql)
**Para:** Desarrolladores  
**Contenido:** Estructura completa de la base de datos (sin datos)  
**Cuándo usar:** Crear la base de datos desde cero

### 🔧 Scripts de Migración
- `db/agregar_campos_paypal.sql` - Campos de PayPal
- `db/aplicar_ofertas.sql` - Sistema de ofertas
- `db/paypal_tables.sql` - Tablas de PayPal
- `db/update_offers_schema.sql` - Actualización de ofertas
- `db/ejemplo_ofertas.sql` - Ejemplos de ofertas

**Cuándo usar:** Actualizar la base de datos existente

---

## 📁 ESTRUCTURA DE ARCHIVOS

```
blushberry/
├── 📚 DOCUMENTACIÓN
│   ├── README.md                      # Documentación principal
│   ├── INICIO_RAPIDO.md              # Guía de inicio rápido
│   ├── GUIA_USUARIO.md               # Guía para usuarios
│   ├── CORRECCIONES_SEGURIDAD.md     # Seguridad implementada
│   ├── RECOVERY_PASSWORD.md          # Sistema de recuperación
│   ├── README_SEGURIDAD.md           # Seguridad general
│   ├── CHECKLIST_GITHUB.md           # Checklist para GitHub
│   ├── QUE_SUBIR_A_GITHUB.md        # Qué subir/no subir
│   ├── RESUMEN_FINAL.md              # Resumen del proyecto
│   └── INDICE_DOCUMENTACION.md       # Este archivo
│
├── 🗄️ BASE DE DATOS
│   └── db/
│       ├── schema_only.sql           # Estructura limpia
│       └── *.sql                     # Scripts de migración
│
├── 🐍 CÓDIGO FUENTE
│   ├── main.py                       # Aplicación principal
│   ├── paypal_email_helper.py        # Helper de PayPal
│   └── paypal_routes_fixed.py        # Rutas de PayPal
│
├── 🎨 FRONTEND
│   ├── templates/                    # Templates HTML
│   └── static/                       # CSS, JS, imágenes
│
├── ⚙️ CONFIGURACIÓN
│   ├── .env.example                  # Plantilla de configuración
│   ├── .gitignore                    # Archivos ignorados
│   └── requirements.txt              # Dependencias Python
│
└── 🔧 SCRIPTS
    └── verificar_antes_subir.bat     # Verificación pre-GitHub
```

---

## 🎯 FLUJO DE LECTURA RECOMENDADO

### Para Desarrolladores Nuevos:
1. **README.md** - Entender el proyecto
2. **INICIO_RAPIDO.md** - Configurar el entorno
3. **CORRECCIONES_SEGURIDAD.md** - Entender la seguridad
4. **GUIA_USUARIO.md** - Conocer las funcionalidades

### Para Usuarios:
1. **GUIA_USUARIO.md** - Aprender a usar la plataforma

### Antes de Subir a GitHub:
1. **QUE_SUBIR_A_GITHUB.md** - Qué incluir
2. **CHECKLIST_GITHUB.md** - Verificar todo
3. **verificar_antes_subir.bat** - Ejecutar script

### Para Mantenimiento:
1. **RESUMEN_FINAL.md** - Estado actual
2. **CORRECCIONES_SEGURIDAD.md** - Seguridad implementada
3. **README.md** - Referencia técnica

---

## 🔍 BÚSQUEDA RÁPIDA

### ¿Cómo instalar?
→ [INICIO_RAPIDO.md](INICIO_RAPIDO.md)

### ¿Cómo usar la plataforma?
→ [GUIA_USUARIO.md](GUIA_USUARIO.md)

### ¿Qué seguridad tiene?
→ [CORRECCIONES_SEGURIDAD.md](CORRECCIONES_SEGURIDAD.md)

### ¿Cómo funciona la recuperación de contraseña?
→ [RECOVERY_PASSWORD.md](RECOVERY_PASSWORD.md)

### ¿Qué subir a GitHub?
→ [QUE_SUBIR_A_GITHUB.md](QUE_SUBIR_A_GITHUB.md)

### ¿Cómo está el proyecto?
→ [RESUMEN_FINAL.md](RESUMEN_FINAL.md)

### ¿Estructura de la base de datos?
→ [db/schema_only.sql](db/schema_only.sql)

---

## 📞 AYUDA

Si no encuentras lo que buscas:
1. Revisa este índice
2. Usa la búsqueda de tu editor (Ctrl+F)
3. Consulta el README.md
4. Abre un issue en GitHub

---

**Última actualización:** Noviembre 2025  
**Total de documentos:** 13 archivos principales
