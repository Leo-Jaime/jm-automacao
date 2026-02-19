import os
import re
import time
from openai import OpenAI
from dados import FAMILIAS, CATEGORIAS, GRUPOS, obter_hierarquia_familia


class ClassificadorIA:
    """Usa a API da OpenAI (GPT-4o-mini) para classificar produtos com nível de confiança."""

    def __init__(self, api_key):
        self.client = None
        self._contexto_compacto = None
        if api_key:
            try:
                self.client = OpenAI(api_key=api_key)
            except Exception as e:
                print(f"❌ Erro OpenAI: {e}")
        else:
            print("⚠️  API_GPT não encontrada no .env")

    def _montar_contexto_compacto(self):
        """Monta lista compacta de famílias: 'ID:CATEGORIA/NOME'."""
        if self._contexto_compacto:
            return self._contexto_compacto

        linhas = []
        for fid, dados in FAMILIAS.items():
            cat = CATEGORIAS.get(dados['categoria_id'], {})
            cat_nome = cat.get('nome', '?')
            linhas.append(f"{fid}:{cat_nome}/{dados['nome']}")

        self._contexto_compacto = "\n".join(linhas)
        return self._contexto_compacto

    def _chamar_api(self, prompt, system_msg, max_tokens=30):
        """Chama a API com retry automático em caso de rate limit."""
        for tentativa in range(2):
            try:
                chat = self.client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": prompt}
                    ],
                    model="gpt-4o-mini",
                    temperature=0.0,
                    max_tokens=max_tokens
                )
                return chat.choices[0].message.content.strip()
            except Exception as e:
                erro_str = str(e)
                if "429" in erro_str or "rate_limit" in erro_str:
                    wait_match = re.search(r'(\d+)m(\d+)', erro_str)
                    if wait_match and tentativa == 0:
                        mins = int(wait_match.group(1))
                        secs = int(wait_match.group(2))
                        total = mins * 60 + secs
                        if total <= 120:
                            print(f"  ⏳ Rate limit. Aguardando {mins}m{secs}s...")
                            time.sleep(total + 2)
                            continue
                    print(f"  ⚠️ Rate limit atingido. Pulando IA.")
                    return None
                else:
                    print(f"  ❌ Erro IA: {e}")
                    return None
        return None

    def classificar(self, nome_produto, ncm, descricao_ncm=None):
        """
        Classifica o produto e retorna (ids, confianca).
        ids = (grupo_id, categoria_id, familia_id)
        confianca = "ALTA", "MEDIA" ou "BAIXA"
        Retorna None se não conseguir classificar.
        """
        if not self.client:
            return None

        print(f"  🤖 Consultando GPT-4o-mini...")

        contexto = self._montar_contexto_compacto()

        desc_ncm_str = f" ({descricao_ncm})" if descricao_ncm else ""
        prompt = f"""Produto: "{nome_produto}" (NCM:{ncm or "?"}{desc_ncm_str})

Siglas: BDJ=Bandeja PO=Pó CHOC=Chocolate LIMP=Limpador PERF=Perfumado COND=Condicionador LIQ=Líquido CONC=Concentrado DESINF=Desinfetante AMAC=Amaciante IQF=Congelado TEMP=Temperado BISC=Biscoito

Regras:
- Pão de Alho/processados→CONGELADOS, não padaria
- BDJ/IQF frango→CORTES DE AVES BANDEJAS
- ATUM/SARDINHA→ENLATADOS não PATES
- Sabores diferentes=mesma família
- SABAO LIQ ROUPA→LAVA ROUPAS LIQUIDO
- SABAO LIQ COZINHA/LOUÇA→DESENGORDUANTE
- DESINF/DESINFETANTE→DESINFETANTES

Famílias (ID:CATEGORIA/NOME):
{contexto}

Responda no formato: ID|CONFIANCA
Onde CONFIANCA é ALTA, MEDIA ou BAIXA.
- ALTA: produto claramente pertence à família (ex: "SABAO EM BARRA" → SABAO EM BARRA)
- MEDIA: produto provavelmente pertence à família mas nome é ambíguo (ex: "KIT FACA DE MESA 3X1" → pode ser UTILIDADES ou FERRAMENTARIA)
- BAIXA: produto muito genérico ou nome não dá pra ter certeza (ex: "PRODUTO DIVERSO XYZ")

Exemplo de resposta: 120|ALTA"""

        system_msg = "Classifique produtos de supermercado. Responda SOMENTE no formato ID|CONFIANCA (ex: 120|ALTA)."

        resp = self._chamar_api(prompt, system_msg, max_tokens=15)
        if not resp:
            return None

        # Parsea resposta: "ID|CONFIANCA"
        confianca = "MEDIA"  # padrão se não conseguir parsear
        partes = resp.split("|")

        nums = re.findall(r'\d+', partes[0])
        if not nums:
            return None

        fid = int(nums[0])

        if len(partes) >= 2:
            conf_texto = partes[1].strip().upper()
            if conf_texto in ("ALTA", "MEDIA", "BAIXA"):
                confianca = conf_texto

        resultado = obter_hierarquia_familia(fid)
        if resultado:
            print(f"  📊 Confiança IA: {confianca}")
            return resultado, confianca
        else:
            print(f"  ⚠️ IA: família ID {fid} não existe.")
            return None
