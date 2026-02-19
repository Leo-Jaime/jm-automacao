import os
import re
import json
import pickle
from dados import FAMILIAS, CATEGORIAS, GRUPOS, obter_hierarquia_familia


class ClassificadorML:
    """
    Classificador baseado em SVM + TF-IDF.
    Treina com nomes de famílias + produtos já classificados.
    Roda 100% local, sem internet, sem custo.
    """

    def __init__(self, arquivo_modelo, arquivo_decisoes):
        self.arquivo_modelo = arquivo_modelo
        self.arquivo_decisoes = arquivo_decisoes
        self.modelo = None
        self.vetorizador = None
        self._carregar_ou_treinar()

    def _carregar_ou_treinar(self):
        """Carrega modelo salvo ou treina novo se necessário."""
        if os.path.exists(self.arquivo_modelo):
            try:
                with open(self.arquivo_modelo, 'rb') as f:
                    dados = pickle.load(f)
                self.modelo = dados['modelo']
                self.vetorizador = dados['vetorizador']
                n_treino = dados.get('n_treino', '?')
                print(f"  📊 ML carregado ({n_treino} exemplos)")
                # Retreina se tem novos produtos
                n_decisoes = self._contar_decisoes()
                if n_decisoes > n_treino:
                    print(f"  🔄 {n_decisoes - n_treino} novos produtos. Retreinando...")
                    self._treinar()
                return
            except Exception:
                pass

        self._treinar()

    def _contar_decisoes(self):
        """Conta produtos no arquivo de decisões."""
        if os.path.exists(self.arquivo_decisoes):
            try:
                with open(self.arquivo_decisoes, 'r', encoding='utf-8') as f:
                    return len(json.load(f))
            except:
                pass
        return 0

    def _normalizar_texto(self, texto):
        """Remove pesos, medidas e caracteres especiais."""
        texto = texto.upper().strip()
        texto = re.sub(r'\b\d+[.,]?\d*\s*(G|GR|KG|ML|L|LT|LTS|UN|UND)\b', '', texto)
        texto = re.sub(r'\b\d+\b', '', texto)
        texto = re.sub(r'[^\w\s]', ' ', texto)
        return ' '.join(texto.split())

    def _montar_dados_treino(self):
        """
        Monta dados de treino combinando:
        1. Nomes das famílias/categorias (dados sintéticos)
        2. Produtos já classificados (dados reais)
        """
        textos = []
        labels = []

        # 1. Dados sintéticos: nomes das famílias como exemplos
        for fid, dados in FAMILIAS.items():
            cat = CATEGORIAS.get(dados['categoria_id'], {})
            cat_nome = cat.get('nome', '')
            familia_nome = dados['nome']

            # Adiciona o nome da família como exemplo
            textos.append(self._normalizar_texto(familia_nome))
            labels.append(fid)

            # Adiciona combinação categoria + família
            textos.append(self._normalizar_texto(f"{cat_nome} {familia_nome}"))
            labels.append(fid)

        # 2. Dados reais: produtos já classificados
        if os.path.exists(self.arquivo_decisoes):
            try:
                with open(self.arquivo_decisoes, 'r', encoding='utf-8') as f:
                    decisoes = json.load(f)

                for nome, dados in decisoes.items():
                    ids = dados['ids'] if isinstance(dados, dict) else dados
                    fid = ids[2]  # família_id
                    textos.append(self._normalizar_texto(nome))
                    labels.append(fid)
            except:
                pass

        return textos, labels

    def _treinar(self):
        """Treina o modelo SVM com TF-IDF."""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.svm import LinearSVC
            from sklearn.pipeline import Pipeline

            textos, labels = self._montar_dados_treino()

            if len(textos) < 10:
                print("  ⚠️ Poucos dados para ML. Pulando treino.")
                return

            # Pipeline: TF-IDF → SVM
            pipeline = Pipeline([
                ('tfidf', TfidfVectorizer(
                    analyzer='char_wb',   # usa caracteres (melhor pra siglas: BDJ, PO)
                    ngram_range=(2, 5),   # bigramas a 5-gramas de caracteres
                    max_features=5000,
                    sublinear_tf=True
                )),
                ('svm', LinearSVC(
                    C=1.0,
                    max_iter=5000,
                    class_weight='balanced'  # equilibra classes com poucos exemplos
                ))
            ])

            pipeline.fit(textos, labels)

            self.vetorizador = pipeline.named_steps['tfidf']
            self.modelo = pipeline

            # Salva modelo
            os.makedirs(os.path.dirname(self.arquivo_modelo), exist_ok=True)
            with open(self.arquivo_modelo, 'wb') as f:
                pickle.dump({
                    'modelo': pipeline,
                    'vetorizador': self.vetorizador,
                    'n_treino': len(textos)
                }, f)

            print(f"  ✅ ML treinado com {len(textos)} exemplos ({self._contar_decisoes()} reais)")

        except ImportError:
            print("  ⚠️ scikit-learn não instalado. Rode: pip install scikit-learn")
        except Exception as e:
            print(f"  ❌ Erro ao treinar ML: {e}")

    def classificar(self, nome_produto):
        """
        Classifica um produto usando o modelo ML.
        Retorna ((g_id, c_id, f_id), confianca) ou None.
        confianca = "ALTA", "MEDIA" ou "BAIXA"
        """
        if not self.modelo:
            return None

        try:
            texto = self._normalizar_texto(nome_produto)
            # Obtém a decisão e a confiança
            fid = self.modelo.predict([texto])[0]

            # Calcula confiança via decision_function
            svm = self.modelo.named_steps['svm']
            decision = svm.decision_function(self.modelo.named_steps['tfidf'].transform([texto]))

            # Para multiclasse, pega o score máximo
            if hasattr(decision, 'ndim') and decision.ndim > 1:
                score = float(decision.max())
            else:
                score = float(abs(decision[0])) if len(decision) == 1 else float(decision.max())

            # Só aceita se confiança > 0.5 (threshold)
            if score < 0.5:
                return None

            # Converte score numérico para nível de confiança
            if score >= 1.5:
                confianca = "ALTA"
            elif score >= 0.8:
                confianca = "MEDIA"
            else:
                confianca = "BAIXA"

            resultado = obter_hierarquia_familia(fid)
            if resultado:
                return resultado, confianca

        except Exception as e:
            print(f"  ❌ Erro ML: {e}")

        return None

    def retreinar(self):
        """Força retreino do modelo."""
        self._treinar()
