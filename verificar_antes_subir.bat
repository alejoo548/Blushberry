@echo off
echo ========================================
echo VERIFICACION ANTES DE SUBIR A GITHUB
echo Blushberry E-commerce
echo ========================================
echo.

echo [1/5] Verificando que .env NO este trackeado...
git ls-files | findstr /C:".env" > nul
if %errorlevel% equ 0 (
    echo [ERROR] .env esta siendo trackeado!
    echo Ejecuta: git rm --cached .env
    pause
    exit /b 1
) else (
    echo [OK] .env NO esta trackeado
)
echo.

echo [2/5] Verificando que .env.example exista...
if exist .env.example (
    echo [OK] .env.example existe
) else (
    echo [ERROR] .env.example NO existe
    pause
    exit /b 1
)
echo.

echo [3/5] Verificando archivos que se van a subir...
git status
echo.

echo [4/5] Archivos que NO deben aparecer:
echo   - .env
echo   - .venv/
echo   - __pycache__/
echo   - *.pyc
echo.

echo [5/5] Verificando .gitignore...
if exist .gitignore (
    echo [OK] .gitignore existe
    findstr /C:".env" .gitignore > nul
    if %errorlevel% equ 0 (
        echo [OK] .env esta en .gitignore
    ) else (
        echo [ERROR] .env NO esta en .gitignore
        pause
        exit /b 1
    )
) else (
    echo [ERROR] .gitignore NO existe
    pause
    exit /b 1
)
echo.

echo ========================================
echo VERIFICACION COMPLETADA
echo ========================================
echo.
echo Si todo esta OK, puedes continuar con:
echo   git add .
echo   git commit -m "Initial commit"
echo   git push -u origin main
echo.
echo IMPORTANTE: Verifica que el repositorio sea PRIVADO
echo.

pause
