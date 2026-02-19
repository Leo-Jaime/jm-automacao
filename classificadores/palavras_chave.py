"""
Classificador por palavras-chave.
Faz match direto entre palavras no nome do produto e nomes de famílias.
Também contém regras manuais para casos específicos.
Roda ANTES da IA — mais rápido, mais barato, mais confiável para casos óbvios.
"""
from dados import FAMILIAS, CATEGORIAS, obter_hierarquia_familia


# ============================================================
# REGRAS MANUAIS (palavra-chave → família ID)
# Tem prioridade sobre o match automático
# ============================================================
REGRAS_MANUAIS = {
    # Congelados: empanados e steaks → HAMBURGER / NUGGETS (206)
    'EMPANADO': 206,
    'STEAK': 206,
    'NUGGETS': 206,
    'NUGGET': 206,
    'HAMBURGUER': 206,
    'HAMBURGER': 206,
    'SORVETE': 167,

    # Laticínios / Friambreria
    'MARGARINA': 145,
    'MUSSARELA': 144,
    'PRESUNTO': 147,
    'MORTADELA': 142,
    'SALAME': 142,
    'REQUEIJAO': 150,

    # Bebidas
    'REFRIGERANTE': 396,
    'REFRIG': 396,
    'CERVEJA': 186,
    'VINHO': 187,
    'WHISKY': 180,
    'CACHACA': 183,
    'ESPUMANTE': 177,
    'ENERGETICO': 195,
    'ISOTÔNICO': 196,
    'ISOTONICO': 196,

    # Limpeza
    'AMACIANTE': 281,
    'AMAC': 281,
    'DESINFETANTE': 263,
    'DESINF': 263,
    'DETERGENTE': 269,
    'ALVEJANTE': 280,

    # Higiene
    'sh': 218,
    'SHAMPOO': 218,
    'CONDICIONADOR': 243,
    'REPELENTE': 231,
    'ESMALTE': 249,
    'ACETONA': 251,

    # Higiene Bucal
    'ENXAGUANTE': 227,

    # Açougue: linguiças e afins
    'LINGUICA': 134,
    'LING': 134,
    'SALSICHA': 141,

    # Enlatados / Conservas
    'SARDINHA': 406,
    'ATUM': 406,
    'ERVILHA': 51,

    # Cereais / Mercearia Seca
    'ARROZ': 81,
    'ACUCAR': 77,
    'MACARRAO': 61,
    'ALETRIA': 61,
    'VINAGRE': 40,
    'KETCHUP': 39,
    'MAIONESE': 58,
    'FAROFA': 75,
    'GELATINA': 24,

    # Bazar / Utilidades
    'CARVAO': 345,
    'LAMPADA': 296,
    'ISQUEIRO': 309,
    'FOSFORO': 309,
    'BRINQUEDO': 350,
    'MANGUEIRA': 353,

    # Pet Shop
    'RACAO': 359,

    # Tabacaria
    'CIGARRO': 357,

    # Têxtil
    'TOALHA': 369,
    'CHINELO': 366,
}

# Palavras que NÃO devem ser classificadas pelo match automático
# (muito genéricas, aparecem em muitos contextos)
PALAVRAS_GENERICAS = {
    'PADRAO', 'USO', 'CONSUMO', 'OUTROS', 'DIVERSAS', 'DIVERSOS',
    'GERAL', 'ESPECIAL', 'PREMIUM', 'TRAD', 'ORIGINAL',
}


class ClassificadorPalavrasChave:
    """
    Classifica produtos por match direto entre nome do produto e famílias.
    1. Primeiro tenta regras manuais (prioridade)
    2. Depois tenta match automático nome↔família
    """

    def __init__(self):
        # Constrói índice invertido: palavra → lista de (familia_id, nome_familia)
        self._indice = {}
        for fid, dados in FAMILIAS.items():
            nome_familia = dados['nome'].upper()
            # Divide o nome da família em palavras
            for palavra in nome_familia.split():
                # Ignora palavras genéricas e curtas
                palavra = palavra.strip('/')
                if len(palavra) < 3 or palavra in PALAVRAS_GENERICAS:
                    continue
                if palavra not in self._indice:
                    self._indice[palavra] = []
                self._indice[palavra].append((fid, nome_familia))

    def classificar(self, nome_produto):
        """
        Tenta classificar por palavras-chave.
        Retorna ((grupo_id, categoria_id, familia_id), confianca) ou None.
        confianca = "ALTA", "MEDIA" ou "BAIXA"
        """
        nome_upper = nome_produto.upper()
        palavras = nome_upper.split()

        # 1. Regras manuais (prioridade máxima → sempre ALTA)
        for palavra in palavras:
            if palavra in REGRAS_MANUAIS:
                fid = REGRAS_MANUAIS[palavra]
                resultado = obter_hierarquia_familia(fid)
                if resultado:
                    return resultado, "ALTA"

        # 2. Match automático: procura palavra do produto que bate com família
        melhor_match = None
        melhor_score = 0

        for palavra in palavras:
            palavra_limpa = palavra.strip('/')
            if len(palavra_limpa) < 4 or palavra_limpa in PALAVRAS_GENERICAS:
                continue
            if palavra_limpa in self._indice:
                for fid, nome_familia in self._indice[palavra_limpa]:
                    # Calcula score: quantas palavras da família aparecem no nome do produto
                    palavras_familia = set(nome_familia.split())
                    palavras_produto = set(palavras)
                    matches = palavras_familia & palavras_produto
                    score = len(matches) / len(palavras_familia)

                    if score > melhor_score:
                        melhor_score = score
                        melhor_match = fid

        # Converte score para nível de confiança
        if melhor_match and melhor_score >= 0.5:
            if melhor_score >= 0.8:
                confianca = "ALTA"
            elif melhor_score >= 0.6:
                confianca = "MEDIA"
            else:
                confianca = "BAIXA"

            resultado = obter_hierarquia_familia(melhor_match)
            if resultado:
                return resultado, confianca

        return None
