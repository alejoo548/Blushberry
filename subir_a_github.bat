@echo off
echo ========================================
echo SUBIENDO BLUSHBERRY A GITHUB
echo ========================================
echo.

echo [1/6] Inicializando repositorio Git...
git init

echo.
echo [2/6] Agregando archivos...
git add .

echo.
echo [3/6] Verificando archivos a subir...
git status
echo.
echo IMPORTANTE: Verifica que .env NO aparezca en la lista
echo Presiona cualquier tecla para continuar o Ctrl+C para cancelar
pause > nul

echo.
echo [4/6] Creando commit...
git commit -m "Initial commit: Blushberry E-commerce platform"

echo.
echo [5/6] Configurando rama principal...
git branch -M main

echo.
echo [6/6] Conectando con GitHub...
git remote add origin https://github.com/alejoo548/Blushberry.git

echo.
echo ========================================
echo LISTO PARA SUBIR
echo ========================================
echo.
echo Ejecuta este comando para subir:
echo git push -u origin main
echo.
echo IMPORTANTE: Asegurate que el repositorio sea PRIVADO
echo.

pause
