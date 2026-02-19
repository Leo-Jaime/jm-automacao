"""
Classificador por NCM (Nomenclatura Comum do Mercosul).
Usa a descrição da BrasilAPI para classificar produtos por palavras-chave.
Roda ENTRE palavras-chave e ML no pipeline.
"""
from dados import FAMILIAS, CATEGORIAS, obter_hierarquia_familia


# ============================================================
# PALAVRAS DA DESCRIÇÃO NCM → FAMÍLIA
# Quando a BrasilAPI retorna a descrição do NCM, procuramos
# palavras-chave que indicam a família correta.
# ============================================================
DESCRICAO_PARA_FAMILIA = {
    # Cosméticos / Capilares
    'DESCOLORANTE': 242,
    'TINTURA': 242,
    'SHAMPOO': 218,
    'CONDICIONADOR': 243,

    # Peixes / Enlatados
    'SARDINHA': 406,
    'ATUM': 406,

    # Carnes
    'LINGUICA': 134,
    'SALSICHA': 141,
    'MORTADELA': 142,
    'PRESUNTO': 147,
    'MARGARINA': 145,
    'IOGURTE': 154,
    'QUEIJO': 138,
    'MUSSARELA': 144,

    # Bebidas
    'CERVEJA': 186,
    'VINHO': 187,
    'REFRIGERANTE': 396,

    # Mercearia
    'ARROZ': 81,
    'ACUCAR': 77,
    'MACARRAO': 61,

    # Limpeza
    'SABAO': 278,
    'DETERGENTE': 269,
    'AMACIANTE': 281,

    # Higiene
    'DESODORANTE': 220,
    'INSETICIDA': 286,

    # Pet Shop
    'RACAO': 359,

    # Tabacaria
    'CIGARRO': 357,

    # Outros
    'CHOCOLATE': 27,
    'BISCOITO': 102,
    'SORVETE': 167,
}


class ClassificadorNCM:
    """
    Classifica produtos usando a descrição do NCM (via BrasilAPI).
    Procura palavras-chave na descrição que indicam a família correta.
    """

    def classificar(self, ncm, descricao_ncm=None):
        """
        Tenta classificar pela descrição do NCM.
        Retorna ((grupo_id, categoria_id, familia_id), confianca) ou None.
        """
        if not descricao_ncm:
            return None

        desc_upper = descricao_ncm.upper()

        for palavra, fid in DESCRICAO_PARA_FAMILIA.items():
            if palavra in desc_upper:
                resultado = obter_hierarquia_familia(fid)
                if resultado:
                    return resultado, "MEDIA"

        return None
