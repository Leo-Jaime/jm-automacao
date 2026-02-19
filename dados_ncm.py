# Mapeamento de NCM (Prefixos) para IDs de Família
# Formato: "PREFIXO_NCM": ID_FAMILIA
# O script irá verificar se o NCM do produto COMEÇA com algum desses prefixos.
# A ordem de verificação será do mais longo para o mais curto (especificidade).

NCM_MAP = {
    # BEBIDAS
    "2201": 150, # Água mineral
    "2202": 151, # Refrigerantes / Bebidas não alcoólicas
    "2203": 152, # Cervejas
    "2204": 153, # Vinhos
    "2208": 154, # Destilados
    
    # PADARIA / MERCEARIA
    "1905": 200, # Pães, Biscoitos, Bolachas
    "1902": 201, # Massas alimentícias
    "1101": 202, # Farinha de trigo
    
    # LATICINIOS
    "0401": 300, # Leite e creme de leite
    "0406": 301, # Queijos
    "0409": 302, # Mel natural
    
    # CARNES
    "0201": 400, # Carnes de bovino frescas
    "0202": 400, # Carnes de bovino congeladas
    "0203": 401, # Carnes de suíno
    "0207": 402, # Carnes de aves
    
    # LIMPEZA
    "3401": 500, # Sabões
    "3402": 501, # Agentes de limpeza
    
    # HIGIENE
    "3305": 600, # Preparações capilares
    "3306": 601, # Higiene bucal
    
    # HORTIFRUTI
    "0701": 700, # Batatas
    "0702": 701, # Tomates
    "0703": 702, # Cebolas
    "0803": 703, # Bananas
    "0804": 704, # Tâmaras, figos, abacaxis
    "0805": 705, # Cítricos
    "0806": 706, # Uvas
    
    # IMPORTANTE: 
    # Adicione aqui os mapeamentos específicos do seu mercado conforme for descobrindo.
    # Exemplo: Se NCM 1234.56.78 for sempre a família X (ID 999), adicione "12345678": 999
}

def buscar_familia_por_ncm(ncm):
    """
    Busca o ID da família correspondente ao NCM.
    Remove pontuação e tenta casar prefixos.
    """
    if not ncm:
        return None
        
    # Remove pontos e espaços
    ncm_limpo = ncm.replace(".", "").replace(" ", "").strip()
    
    # Ordena chaves por tamanho decrescente (match mais específico primeiro)
    prefixos_ordenados = sorted(NCM_MAP.keys(), key=len, reverse=True)
    
    for prefixo in prefixos_ordenados:
        if ncm_limpo.startswith(prefixo):
            return NCM_MAP[prefixo]
            
    return None

import requests

def consultar_ncm_brasilapi(ncm):
    """
    Consulta a API do BrasilAPI para obter a descrição do NCM.
    Retorna a descrição ou None se não encontrar ou der erro.
    """
    if not ncm:
        return None
        
    ncm_limpo = ncm.replace(".", "").replace(" ", "").strip()
    
    try:
        url = f"https://brasilapi.com.br/api/ncm/v1/{ncm_limpo}"
        # Timeout curto para não travar a automação
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            dados = resp.json()
            return dados.get("descricao", None)
    except Exception as e:
        print(f"  ❌ Erro BrasilAPI: {e}")
        
    return None
