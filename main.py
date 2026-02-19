"""
JM Automação - Classificação de Produtos
Prioridade: Memória → ML (SVM) → IA (OpenAI)

Fluxo: lê produtos.csv → pesquisa cada um por nome → classifica → salva
"""
import sys
import os
import csv
import datetime

from dotenv import load_dotenv

# Configura saída para UTF-8 (robusto para Windows CMD)
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

# Carrega variáveis de ambiente
load_dotenv()

# Importa módulos do projeto
from dados import GRUPOS, CATEGORIAS, FAMILIAS
from dados_ncm import consultar_ncm_brasilapi
from classificadores import ClassificadorMemorizado, ClassificadorML, ClassificadorIA, ClassificadorPalavrasChave, ClassificadorNCM
from navegacao import (
    iniciar_navegador, fazer_login, navegar_para_lista,
    pesquisar_produto, voltar_para_lista,
    ler_produto_atual, preencher_produto, salvar_produto
)
from terminal_utils import print_icon, get_icon

from progresso import (
    carregar_processados, marcar_processado,
    registrar_uso_consumo, registrar_incerto,
    registrar_nao_encontrado
)

# ============================================================
# CONFIGURAÇÕES
# ============================================================
URL_LOGIN = os.getenv("URL_LOGIN")
URL_LISTA = os.getenv("URL_LISTA")
LOGIN_PIN = os.getenv("LOGIN_PIN")
LOGIN_SENHA = os.getenv("LOGIN_SENHA")
API_GPT = os.getenv("API_GPT")

DELAY_CARREGAMENTO = 4 ## era 8 mudei pra 4
DELAY_SEGURO = 2

# Caminhos
DIR_BASE = os.path.dirname(__file__)
DIR_OUTPUT = os.path.join(DIR_BASE, "output")
DIR_MODELOS = os.path.join(DIR_BASE, "modelos")
ARQUIVO_DECISOES = os.path.join(DIR_OUTPUT, "decisoes_classificacao.json")
ARQUIVO_LOG = os.path.join(DIR_OUTPUT, "relatorio_modificacoes.csv")
ARQUIVO_MODELO = os.path.join(DIR_MODELOS, "classificador.pkl")
ARQUIVO_PRODUTOS = os.path.join(DIR_BASE, "produtos.csv")

# Garante que as pastas existem
os.makedirs(DIR_OUTPUT, exist_ok=True)
os.makedirs(DIR_MODELOS, exist_ok=True)


# ============================================================
# FUNÇÃO DE LOG CSV
# ============================================================
def registrar_log(produto, status, origem, g_antes, c_antes, f_antes, g_depois, c_depois, f_depois):
    try:
        existe = os.path.exists(ARQUIVO_LOG)
        with open(ARQUIVO_LOG, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            if not existe:
                writer.writerow(["Data/Hora", "Produto", "Status", "Origem",
                                 "G_Antes", "C_Antes", "F_Antes",
                                 "G_Depois", "C_Depois", "F_Depois"])
            agora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            writer.writerow([agora, produto, status, origem,
                             g_antes, c_antes, f_antes,
                             g_depois, c_depois, f_depois])
    except Exception as e:
        print_icon("ERROR", f"Erro log: {e}")


# ============================================================
# CARREGAR LISTA DE PRODUTOS DO CSV
# ============================================================
def carregar_lista_produtos():
    """Carrega a lista de nomes de produtos do arquivo produtos.csv."""
    produtos = []
    if not os.path.exists(ARQUIVO_PRODUTOS):
        print_icon("ERROR", f"Arquivo não encontrado: {ARQUIVO_PRODUTOS}")
        return produtos

    with open(ARQUIVO_PRODUTOS, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            nome = row.get('NOME_PRODUTOS', '').strip()
            if nome:
                produtos.append(nome)

    print_icon("INFO", f"{len(produtos)} produtos carregados de produtos.csv")
    return produtos


# ============================================================
# EXPANSÃO DE SIGLAS / ABREVIAÇÕES
# ============================================================
SIGLAS_PRODUTO = {
    # Cosméticos / Capilares
    'SH': 'SHAMPOO',
    'COND': 'CONDICIONADOR',
    'DESC': 'DESCOLORANTE',
    'HIDR': 'HIDRATANTE',
    'CR': 'CREME',
    'LISS': 'LISO',
    'TINT': 'TINTURA',

    # Alimentos
    'CHOC': 'CHOCOLATE',
    'BISC': 'BISCOITO',
    'MAC': 'MACARRAO',
    'MARG': 'MARGARINA',
    'ACU': 'ACUCAR',
    'CERV': 'CERVEJA',

    # Limpeza
    'LIMP': 'LIMPADOR',
    'PERF': 'PERFUMADO',
    'DESINF': 'DESINFETANTE',
    'AMAC': 'AMACIANTE',
    'DET': 'DETERGENTE',
    'CONC': 'CONCENTRADO',
    'DESENG': 'DESENGORDUANTE',
    'ALVEJ': 'ALVEJANTE',

    # Bebidas
    'REFRIG': 'REFRIGERANTE',
    'ENERG': 'ENERGETICO',

    # Medidas / Formato
    'LIQ': 'LIQUIDO',
    'PO': 'PO',
    'BDJ': 'BANDEJA',
    'IQF': 'CONGELADO',
    'TEMP': 'TEMPERADO',
    'SACH': 'SACHE',
    'TP': 'TETRA PAK',

    # Higiene
    'SAB': 'SABONETE',
    'DES': 'DESODORANTE',
    'PROT': 'PROTETOR',

    # Geral
    'TRAD': 'TRADICIONAL',
    'ORIG': 'ORIGINAL',
    'INFANT': 'INFANTIL',
}

def expandir_nome(nome):
    """
    Expande siglas/abreviações no nome do produto.
    Retorna o nome expandido (em maiúsculo).
    Exemplo: "PO DESC CARE LISS CAMOMILA" → "PO DESCOLORANTE CARE LISO CAMOMILA"
    """
    palavras = nome.upper().split()
    expandidas = []
    for p in palavras:
        expandidas.append(SIGLAS_PRODUTO.get(p, p))
    return ' '.join(expandidas)

# ============================================================
# LOOP PRINCIPAL
# ============================================================
def main():
    print("=" * 55)
    print("  JM Automação - Classificação de Produtos")
    print("  Prioridade: Memória → Palavras-chave → ML → IA (OpenAI)")
    print("  Modo: Pesquisa por Nome")
    print("=" * 55)

    # Carrega lista de produtos e progresso
    lista_produtos = carregar_lista_produtos()
    if not lista_produtos:
        print_icon("ERROR", "Nenhum produto para processar.")
        return

    processados = carregar_processados()
    pendentes = [p for p in lista_produtos if p.strip().upper() not in processados]
    print(f"{get_icon('CHECK')}{len(processados)} já processados, {len(pendentes)} pendentes")

    if not pendentes:
        print("🏁 Todos os produtos já foram processados!")
        return

    # Inicializa classificadores
    print()
    print_icon("GEAR", "Carregando classificadores...")
    memoria = ClassificadorMemorizado(ARQUIVO_DECISOES)
    palavras = ClassificadorPalavrasChave()
    ncm_classif = ClassificadorNCM()
    ml = ClassificadorML(ARQUIVO_MODELO, ARQUIVO_DECISOES)
    ia = ClassificadorIA(API_GPT)

    # Navegador
    driver = iniciar_navegador(URL_LOGIN)
    if not fazer_login(driver, LOGIN_PIN, LOGIN_SENHA):
        return

    # Navega para a tela de lista
    navegar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)

    count = 0
    classificados = 0
    erros_seguidos = 0

    for nome_csv in pendentes:
        count += 1
        print(f"\n{'━'*55}")
        print(f"  [{count}/{len(pendentes)}] 🔍 Pesquisando: {nome_csv[:50]}...")

        # Pesquisa o produto pelo nome
        encontrou = pesquisar_produto(driver, nome_csv, DELAY_SEGURO)
        if not encontrou:
            print(f"  {get_icon('WARNING')}Não encontrado. Pulando...")
            marcar_processado(nome_csv, "NAO_ENCONTRADO")
            registrar_nao_encontrado(nome_csv)
            # Volta para a lista para pesquisar o próximo
            voltar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)
            erros_seguidos += 1
            if erros_seguidos >= 5:
                print(f"  {get_icon('ERROR')}5 erros seguidos. Parando...")
                break
            continue

        erros_seguidos = 0

        # Lê os dados do produto
        prod = ler_produto_atual(driver)
        if not prod:
            print(f"  {get_icon('WARNING')}Erro na leitura do produto. Pulando...")
            marcar_processado(nome_csv, "ERRO_LEITURA")
            voltar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)
            continue

        nome = prod['nome']
        g_atual = prod['grupo_nome']
        c_atual = prod['categoria_nome']
        f_atual = prod['familia_nome']
        ncm = prod['ncm']

        # Verifica se tem "PADRAO" em qualquer nível
        e_padrao = (
            "PADRAO" in g_atual.upper() or
            "PADRAO" in c_atual.upper() or
            "PADRAO" in f_atual.upper()
        )

        if not e_padrao:
            # Produto já classificado — aprendizado contínuo
            try:
                g_id_val = int(prod['grupo_id'])
                c_id_val = int(prod['categoria_id'])
                f_id_val = int(prod['familia_id'])
                if g_id_val > 0 and c_id_val > 0 and f_id_val > 0:
                    memoria.registrar(nome, g_id_val, c_id_val, f_id_val, g_atual, c_atual, f_atual)
                    registrar_log(nome, "APRENDIDO", "SISTEMA",
                                  g_atual, c_atual, f_atual,
                                  g_atual, c_atual, f_atual)
            except ValueError:
                pass

            print(f"  {get_icon('CHECK')}Já classificado: {nome[:40]}  ({f_atual})")
            marcar_processado(nome_csv, "APRENDIDO")
            voltar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)
            continue

        # === PRODUTO PRECISA CLASSIFICAR ===
        print(f"  {get_icon('WARNING')} PADRAO detectado → {nome[:40]}")
        
        # Expande abreviações no nome para melhorar classificação
        nome_expandido = expandir_nome(nome)
        if nome_expandido != nome.upper():
            print(f"       Expandido: {nome_expandido[:50]}")

        # Filtro de KITs (conforme solicitação do usuário)
        if "KIT" in nome.upper():
            print(f"  📋 Produto KIT detectado → Enviando para conferência manual.")
            registrar_incerto(nome, "???", "???", "???", "SISTEMA", "produto_kit")
            marcar_processado(nome_csv, "INCERTO_KIT")
            voltar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)
            continue

        print(f"       Atual: {g_atual} / {c_atual} / {f_atual}")

        sugestao = None
        nomes_mem = None
        origem = ""
        confianca_ia = None  # nível de confiança da IA (ALTA, MEDIA, BAIXA)

        # 1. Memória (exata + fuzzy) — usa nome ORIGINAL
        res, nomes_mem, tipo_match = memoria.classificar(nome)
        if res:
            sugestao = res
            if tipo_match == "EXATO":
                origem = f"{get_icon('BRAIN')}Memória"
            else:
                origem = f"{get_icon('BRAIN')}Memória ({tipo_match})"

        # 2. Palavras-chave (match direto nome↔família) — usa nome EXPANDIDO
        confianca_pc = None
        if not sugestao:
            res_pc = palavras.classificar(nome_expandido)
            if res_pc:
                sugestao, confianca_pc = res_pc
                origem = f"{get_icon('KEY')}Palavras-chave ({confianca_pc})"

        # Consulta descrição NCM (usada pelo classificador NCM e pela IA)
        # Só consulta se memória e palavras-chave não resolveram
        descricao_ncm = None
        if not sugestao:
            descricao_ncm = consultar_ncm_brasilapi(ncm)
            if descricao_ncm:
                print(f"  {get_icon('SEARCH')}BrasilAPI: {descricao_ncm}")

        # 3. NCM (código fiscal → família)
        confianca_ncm = None
        if not sugestao:
            res_ncm = ncm_classif.classificar(ncm, descricao_ncm)
            if res_ncm:
                sugestao, confianca_ncm = res_ncm
                origem = f"📦NCM ({confianca_ncm})"

        # 4. ML local (SVM) — usa nome EXPANDIDO
        confianca_ml = None
        if not sugestao:
            res_ml = ml.classificar(nome_expandido)
            if res_ml:
                sugestao, confianca_ml = res_ml
                origem = f"{get_icon('ML')}ML ({confianca_ml})"

        # 5. IA (OpenAI) - fallback — usa nome EXPANDIDO
        if not sugestao:
            res_ia = ia.classificar(nome_expandido, ncm, descricao_ncm)
            if res_ia:
                sugestao, confianca_ia = res_ia
                origem = f"{get_icon('IA')}IA ({confianca_ia})"

        acao = "MANTER"
        novo_g, novo_c, novo_f = None, None, None
        gnome, cnome, fnome = "???", "???", "???"

        if sugestao:
            gid, cid, fid = sugestao

            # Resolve nomes
            if nomes_mem:
                gnome, cnome, fnome = nomes_mem
            else:
                gnome = GRUPOS.get(gid, "???")
                cnome = CATEGORIAS.get(cid, {}).get('nome', "???")
                fnome = FAMILIAS.get(fid, {}).get('nome', "???")

            novo_g, novo_c, novo_f = gid, cid, fid

            # Verifica se é USO E CONSUMO → exportar para conferência
            if "USO" in gnome.upper() and "CONSUMO" in gnome.upper():
                print(f"  📋 USO E CONSUMO ({origem}) → exportando para conferência")
                registrar_uso_consumo(nome, gnome, cnome, fnome, origem)
                marcar_processado(nome_csv, "USO_CONSUMO")
                registrar_log(nome, "USO_CONSUMO", origem,
                              g_atual, c_atual, f_atual,
                              gnome, cnome, fnome)
                voltar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)
                continue

            # Verifica se a classificação é incerta
            e_incerto = False
            motivo_incerto = ""

            # IDs não resolvidos
            if gnome == "???" or cnome == "???" or fnome == "???":
                e_incerto = True
                motivo_incerto = "ids_nao_resolvidos"
            # IA com confiança BAIXA
            elif confianca_ia == "BAIXA":
                e_incerto = True
                motivo_incerto = "ia_confianca_baixa"
            # Palavras-chave com confiança BAIXA
            elif confianca_pc == "BAIXA":
                e_incerto = True
                motivo_incerto = "palavras_chave_confianca_baixa"
            # ML com confiança BAIXA
            elif confianca_ml == "BAIXA":
                e_incerto = True
                motivo_incerto = "ml_confianca_baixa"
            # Match fuzzy com família "A DEFINIR"
            elif "SIMILAR" in origem and "A DEFINIR" in fnome.upper():
                e_incerto = True
                motivo_incerto = "fuzzy_a_definir"

            if e_incerto:
                print(f"  ❓ Classificação incerta ({origem}): {gnome} > {cnome} > {fnome}")
                print(f"     Motivo: {motivo_incerto}")
                registrar_incerto(nome, gnome, cnome, fnome, origem, motivo_incerto)
                marcar_processado(nome_csv, "INCERTO")
                registrar_log(nome, "INCERTO", origem,
                              g_atual, c_atual, f_atual,
                              gnome, cnome, fnome)
                voltar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)
                continue

            print(f"  {get_icon('LIGHT')}Sugestão ({origem}): {gnome} > {cnome} > {fnome}")
            resp = input(f"\n{get_icon('CHECK')}[Enter] Aceitar | [n] Pular | [m] Manual: ").lower().strip()
            # Mudei no código original para usar o ícone no input também se necessário, mas aqui vamos manter o texto

            if resp == '':
                acao = "SALVAR"
                memoria.registrar(nome, gid, cid, fid, gnome, cnome, fnome)
            elif resp == 'm':
                acao = "MANUAL"
            else:
                acao = "PULAR"
        else:
            print(f"  {get_icon('QUESTION')}Sem sugestão automática.")
            resp = input(f"{get_icon('CHECK')}[Enter] Pular | [m] Manual: ").lower().strip()
            if resp == 'm':
                acao = "MANUAL"
            else:
                acao = "PULAR"

        # Executa ação
        if acao == "MANUAL":
            input("✏️ Faça a alteração no navegador e tecle ENTER...")
            novo_prod = ler_produto_atual(driver)
            if novo_prod:
                registrar_log(nome, "ALTERADO", "MANUAL",
                              g_atual, c_atual, f_atual,
                              novo_prod['grupo_nome'], novo_prod['categoria_nome'], novo_prod['familia_nome'])
                try:
                    mg = int(novo_prod['grupo_id'])
                    mc = int(novo_prod['categoria_id'])
                    mf = int(novo_prod['familia_id'])
                    if mg > 0 and mc > 0 and mf > 0:
                        memoria.registrar(nome, mg, mc, mf,
                                          novo_prod['grupo_nome'], novo_prod['categoria_nome'], novo_prod['familia_nome'])
                        print_icon("BRAIN", "Memorizado!")
                except ValueError:
                    pass
            else:
                registrar_log(nome, "ALTERADO", "MANUAL",
                              g_atual, c_atual, f_atual,
                              "MANUAL", "MANUAL", "MANUAL")

            classificados += 1
            salvar_produto(driver)
            marcar_processado(nome_csv, "CLASSIFICADO_MANUAL")

        elif acao == "SALVAR":
            if novo_g and novo_c and novo_f:
                preencher_produto(driver, novo_g, novo_c, novo_f)
                registrar_log(nome, "ALTERADO", origem,
                              g_atual, c_atual, f_atual,
                              gnome, cnome, fnome)

            classificados += 1
            salvar_produto(driver)
            marcar_processado(nome_csv, "CLASSIFICADO")

        else:  # PULAR
            registrar_log(nome, "PULADO", "N/A",
                          g_atual, c_atual, f_atual,
                          g_atual, c_atual, f_atual)
            marcar_processado(nome_csv, "PULADO")

        # Volta para a lista para pesquisar o próximo
        voltar_para_lista(driver, URL_LISTA, DELAY_CARREGAMENTO)

        # Retreina ML a cada 10 classificações
        if classificados > 0 and classificados % 10 == 0:
            print_icon("LOOP", f"Retreinando ML ({classificados} novos)...")
            ml.retreinar()

    print_icon("FLAG", f"Fim! {count} produtos processados, {classificados} classificados.")
    driver.quit()


if __name__ == "__main__":
    main()
