import sys
from colorama import init, Fore, Style

# Inicializa colorama para suporte a cores no Windows
init(autoreset=True)

# Mapeamento de Emojis para Símbolos Compatíveis (Fallback)
ICONS = {
    "CHECK": (Fore.GREEN + "[OK] " + Style.RESET_ALL, "✅"),
    "ERROR": (Fore.RED + "[X] " + Style.RESET_ALL, "❌"),
    "SEARCH": (Fore.CYAN + "[BUSCA] " + Style.RESET_ALL, "🔍"),
    "BRAIN": (Fore.MAGENTA + "[MEM] " + Style.RESET_ALL, "🧠"),
    "ML": (Fore.BLUE + "[ML] " + Style.RESET_ALL, "📊"),
    "IA": (Fore.YELLOW + "[IA] " + Style.RESET_ALL, "🤖"),
    "KEY": (Fore.YELLOW + "[KEY] " + Style.RESET_ALL, "🔑"),
    "WARNING": (Fore.YELLOW + "[!] " + Style.RESET_ALL, "⚠️"),
    "NOTE": (Fore.WHITE + "[i] " + Style.RESET_ALL, "📋"),
    "INFO": (Fore.WHITE + "[*] " + Style.RESET_ALL, "📄"),
    "GEAR": (Fore.WHITE + "[+] " + Style.RESET_ALL, "⚙️"),
    "FLAG": (Fore.GREEN + "[FIM] " + Style.RESET_ALL, "🏁"),
    "LOOP": (Fore.CYAN + "[...] " + Style.RESET_ALL, "🔄"),
    "EDIT": (Fore.YELLOW + "[EDICAO] " + Style.RESET_ALL, "✏️"),
    "QUESTION": (Fore.CYAN + "[?] " + Style.RESET_ALL, "❓"),
    "LIGHT": (Fore.YELLOW + "[DICA] " + Style.RESET_ALL, "💡"),
}

def get_icon(name, default=""):
    """
    Retorna o ícone colorido para CMD clássico. 
    Sempre usamos o fallback no Windows CMD para evitar quadradinhos.
    """
    if name in ICONS:
        return ICONS[name][0]
    return default

def print_icon(icon_name, message, end="\n"):
    """Wrapper para printar com ícone e cor."""
    print(f"{get_icon(icon_name)}{message}", end=end)
