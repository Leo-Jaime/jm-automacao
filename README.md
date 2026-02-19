# 🤖 JM Automação — Classificação de Produtos

Sistema de automação para classificação automática de produtos no **JM Sistemas** (sistema PDV para mercados), utilizando múltiplas camadas de inteligência (regras, ML e IA) para maximizar a assertividade.

## � Screenshots

![Terminal — Pipeline de classificação em ação](imagens/print1.png)

![Terminal — Resultado da classificação](imagens/print2.png)

## �📋 O que faz

O sistema lê uma lista de produtos de um arquivo CSV, acessa o ERP via navegador automatizado (Selenium), e classifica cada produto na hierarquia correta:

```
GRUPO → CATEGORIA → FAMÍLIA
```

**Exemplo:** `ARROZ TIO JOAO 5KG` → `MERCEARIA SECA > CEREAIS > ARROZ BASICO`

---

## 🧠 Pipeline de Classificação

O sistema tenta classificar o produto em **5 etapas**, parando na primeira que funcionar:

| Ordem | Classificador | Descrição | Confiança |
|-------|--------------|-----------|-----------|
| 1️⃣ | **Memória** | Busca decisões anteriores (match exato + fuzzy 70%) | ALTA |
| 2️⃣ | **Palavras-chave** | Regras manuais + match com nomes de famílias | ALTA / MEDIA |
| 3️⃣ | **NCM** | Descrição do código fiscal via BrasilAPI | MEDIA |
| 4️⃣ | **ML (SVM)** | Modelo treinado com TF-IDF + LinearSVC | ALTA / MEDIA / BAIXA |
| 5️⃣ | **IA (GPT)** | OpenAI GPT-4o-mini como fallback inteligente | ALTA / MEDIA / BAIXA |

### Funcionalidades extras

- **Expansão de siglas** — Abreviações como `SH`, `MAC`, `DESC` são expandidas antes da classificação (`SH` → `SHAMPOO`, `MAC` → `MACARRAO`)
- **Detecção de incerteza** — Produtos com confiança BAIXA são marcados como incertos para conferência manual
- **Aprendizado contínuo** — Cada classificação aceita alimenta a memória e retreina o ML
- **Filtro de KITs** — Produtos KIT são separados para conferência manual
- **Filtro de Uso & Consumo** — Identificação automática de produtos de uso interno

---

## 📁 Estrutura do Projeto

```
jm-automacao/
├── main.py                    # Script principal (pipeline + navegação)
├── terminal_utils.py          # Ícones e formatação do terminal
├── progresso.py               # Controle de progresso e relatórios
├── dados_ncm.py               # Consulta NCM via BrasilAPI
│
├── classificadores/           # Módulos de classificação
│   ├── memoria.py             #   Match exato + fuzzy
│   ├── palavras_chave.py      #   Regras manuais
│   ├── ncm.py                 #   Classificação por NCM
│   ├── ml.py                  #   Machine Learning (SVM)
│   └── ia.py                  #   OpenAI GPT-4o-mini
│
├── dados/                     # Dados de referência
│   ├── categorias.py          #   Grupos, Categorias e Famílias
│   └── ncm.py                 #   Funções auxiliares de NCM
│
├── navegacao/                 # Automação do navegador
│   ├── browser.py             #   Selenium (login, navegação)
│   └── produto.py             #   Leitura/escrita de campos
│
├── output/                    # Arquivos gerados (gitignored)
│   ├── decisoes_classificacao.json
│   ├── produtos_processados.csv
│   ├── relatorio_modificacoes.csv
│   ├── incertos_conferencia.csv
│   └── uso_consumo_conferencia.csv
│
├── modelos/                   # Modelo ML treinado (gitignored)
│   └── classificador.pkl
│
├── imagens/                   # Screenshots do sistema
│   ├── print1.png
│   └── print2.png
│
├── produtos.csv               # Lista de produtos (gitignored)
├── .env                       # Credenciais e URLs (gitignored)
├── requirements.txt           # Dependências Python
└── executar_automacao.bat     # Atalho para executar
```

---

## 🚀 Como usar

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar o `.env`

Crie um arquivo `.env` na raiz com as variáveis necessárias:

```env
LOGIN_PIN=seu_pin
LOGIN_SENHA=sua_senha
URL_LOGIN=url_do_erp
URL_LISTA=url_da_lista_de_produtos
API_GPT=sua_chave_openai
```

### 3. Preparar o CSV

Coloque o arquivo `produtos.csv` na raiz com a coluna `NOME_PRODUTOS`.

### 4. Executar

```bash
python main.py
```

Ou use o atalho `executar_automacao.bat`.

---

## 🛠️ Tecnologias

| Tecnologia | Uso |
|-----------|-----|
| **Python 3.12+** | Linguagem principal |
| **Selenium** | Automação do navegador (Chrome) |
| **scikit-learn** | ML (TF-IDF + LinearSVC) |
| **OpenAI API** | Classificação por IA (GPT-4o-mini) |
| **BrasilAPI** | Consulta de descrições NCM |
| **python-dotenv** | Gerenciamento de variáveis de ambiente |

---

## 📊 Arquivos de saída

| Arquivo | Descrição |
|---------|-----------|
| `decisoes_classificacao.json` | Memória do sistema (decisões anteriores) |
| `produtos_processados.csv` | Registro de produtos já processados |
| `relatorio_modificacoes.csv` | Log de todas as classificações feitas |
| `incertos_conferencia.csv` | Produtos com classificação incerta |
| `uso_consumo_conferencia.csv` | Produtos identificados como uso & consumo |

---

## 📝 Como melhorar a assertividade

1. **Adicionar regras manuais** em `classificadores/palavras_chave.py` → `REGRAS_MANUAIS`
2. **Adicionar siglas** em `main.py` → `SIGLAS_PRODUTO`
3. **Rodar mais produtos** — a memória e o ML melhoram automaticamente com mais dados
4. **Revisar incertos** — produtos em `incertos_conferencia.csv` indicam onde o sistema precisa de mais regras
