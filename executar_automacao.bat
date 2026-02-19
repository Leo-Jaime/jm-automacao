@echo off
:: JM Automação - Script de Inicialização UTF-8
:: Garante que o terminal suporte emojis e caracteres especiais

:: Configura a página de código para UTF-8 (65001)
chcp 65001 > nul

:: Define a codificação do Python para UTF-8
set PYTHONIOENCODING=utf-8

:: Navega para o diretório do script (mesmo diretório deste arquivo .bat)
cd /d "%~dp0"

:: Tenta executar o script com python
python main.py

:: Mantém o terminal aberto se houver erro ou ao finalizar
if %errorlevel% neq 0 (
    echo.
    echo [!] Ocorreu um erro ao executar o script.
    pause
) else (
    echo.
    echo [OK] Execução finalizada com sucesso.
    pause
)
