import os
import re
import json

# Palavras comuns que devem ser ignoradas na comparação fuzzy
PALAVRAS_IGNORAR = {
    'UN', 'UND', 'UNID', 'UNIDADE', 'PCT', 'PACOTE', 'CX', 'CAIXA',
    'PT', 'FD', 'FARDO', 'DP', 'DZ', 'KIT', 'DISPLAY', 'BANDEJA',
    'COM', 'SEM', 'PARA', 'DE', 'DO', 'DA', 'DOS', 'DAS', 'EM', 'E', 'A', 'O',
}


class ClassificadorMemorizado:
    """
    Classifica baseado em decisões anteriores.
    Suporta match EXATO e FUZZY (por similaridade de palavras).
    """
    def __init__(self, arquivo_decisoes):
        self.arquivo = arquivo_decisoes
        self.decisoes = {}
        self._load()

    def _load(self):
        if os.path.exists(self.arquivo):
            with open(self.arquivo, 'r', encoding='utf-8') as f:
                self.decisoes = json.load(f)

    def _save(self):
        os.makedirs(os.path.dirname(self.arquivo), exist_ok=True)
        with open(self.arquivo, 'w', encoding='utf-8') as f:
            json.dump(self.decisoes, f, ensure_ascii=False, indent=2)

    def _chave(self, nome):
        return nome.strip().upper()

    def _normalizar(self, nome):
        texto = nome.upper().strip()
        texto = re.sub(r'\b\d+[.,]?\d*\s*(G|GR|KG|ML|L|LT|LTS|UN|UND|UNID|PCT|CX|FD)\b', '', texto)
        texto = re.sub(r'\b\d+\b', '', texto)
        texto = re.sub(r'[^\w\s]', ' ', texto)
        palavras = set(texto.split())
        palavras -= PALAVRAS_IGNORAR
        return palavras

    def classificar(self, nome):
        """
        Tenta classificar por match exato primeiro, depois por similaridade.
        Retorna (resultado, nomes, tipo_match).
        """
        chave = self._chave(nome)

        # 1. Match exato
        if chave in self.decisoes:
            dados = self.decisoes[chave]
            ids = dados['ids'] if isinstance(dados, dict) else dados
            nomes = dados.get('nomes') if isinstance(dados, dict) else None
            return ids, nomes, "EXATO"

        # 2. Match fuzzy
        palavras_produto = self._normalizar(nome)
        if len(palavras_produto) < 2:
            return None, None, None

        melhor_score = 0
        melhor_dados = None
        melhor_nome = None

        for nome_salvo, dados in self.decisoes.items():
            palavras_salvo = self._normalizar(nome_salvo)
            if len(palavras_salvo) < 2:
                continue
            comuns = palavras_produto & palavras_salvo
            total = max(len(palavras_produto), len(palavras_salvo))
            if total > 0:
                score = len(comuns) / total
                if score > melhor_score:
                    melhor_score = score
                    melhor_dados = dados
                    melhor_nome = nome_salvo

        if melhor_score >= 0.7 and melhor_dados:
            ids = melhor_dados['ids'] if isinstance(melhor_dados, dict) else melhor_dados
            nomes = melhor_dados.get('nomes') if isinstance(melhor_dados, dict) else None
            return ids, nomes, f"SIMILAR:{melhor_nome}"

        return None, None, None

    def registrar(self, nome, g, c, f, g_nome=None, c_nome=None, f_nome=None):
        """Registra com IDs e nomes."""
        dados = {'ids': [g, c, f]}
        if g_nome and c_nome and f_nome:
            dados['nomes'] = [g_nome, c_nome, f_nome]
        self.decisoes[self._chave(nome)] = dados
        self._save()
