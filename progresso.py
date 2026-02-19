"""
Módulo de rastreamento de progresso.
Mantém registro de quais produtos já foram processados,
permitindo que o script continue de onde parou.
"""
import os
import csv


ARQUIVO_PROCESSADOS = os.path.join(os.path.dirname(__file__), "output", "produtos_processados.csv")
ARQUIVO_USO_CONSUMO = os.path.join(os.path.dirname(__file__), "output", "uso_consumo_conferencia.csv")
ARQUIVO_INCERTOS = os.path.join(os.path.dirname(__file__), "output", "incertos_conferencia.csv")
ARQUIVO_NAO_ENCONTRADOS = os.path.join(os.path.dirname(__file__), "output", "nao_encontrados.csv")


def carregar_processados():
    """Carrega o conjunto de nomes de produtos já processados."""
    processados = set()
    if os.path.exists(ARQUIVO_PROCESSADOS):
        with open(ARQUIVO_PROCESSADOS, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=';')
            for row in reader:
                processados.add(row['NOME_PRODUTO'].strip().upper())
    return processados


def marcar_processado(nome, status):
    """
    Registra um produto como processado.
    status: CLASSIFICADO, APRENDIDO, PULADO, USO_CONSUMO, INCERTO, etc.
    """
    existe = os.path.exists(ARQUIVO_PROCESSADOS)
    os.makedirs(os.path.dirname(ARQUIVO_PROCESSADOS), exist_ok=True)
    with open(ARQUIVO_PROCESSADOS, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        if not existe:
            writer.writerow(["NOME_PRODUTO", "STATUS"])
        writer.writerow([nome.strip().upper(), status])


def registrar_uso_consumo(nome, grupo, categoria, familia, origem):
    """Registra produto classificado como USO E CONSUMO para conferência manual."""
    existe = os.path.exists(ARQUIVO_USO_CONSUMO)
    os.makedirs(os.path.dirname(ARQUIVO_USO_CONSUMO), exist_ok=True)
    with open(ARQUIVO_USO_CONSUMO, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        if not existe:
            writer.writerow(["NOME_PRODUTO", "GRUPO", "CATEGORIA", "FAMILIA", "ORIGEM"])
        writer.writerow([nome, grupo, categoria, familia, origem])


def registrar_incerto(nome, grupo_sugerido, categoria_sugerida, familia_sugerida, origem, motivo):
    """Registra produto com classificação incerta para conferência manual."""
    existe = os.path.exists(ARQUIVO_INCERTOS)
    os.makedirs(os.path.dirname(ARQUIVO_INCERTOS), exist_ok=True)
    with open(ARQUIVO_INCERTOS, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        if not existe:
            writer.writerow(["NOME_PRODUTO", "GRUPO_SUGERIDO", "CATEGORIA_SUGERIDA",
                             "FAMILIA_SUGERIDA", "ORIGEM", "MOTIVO"])
        writer.writerow([nome, grupo_sugerido, categoria_sugerida,
                         familia_sugerida, origem, motivo])


def registrar_nao_encontrado(nome):
    """Registra produto que não foi encontrado na pesquisa do sistema."""
    existe = os.path.exists(ARQUIVO_NAO_ENCONTRADOS)
    os.makedirs(os.path.dirname(ARQUIVO_NAO_ENCONTRADOS), exist_ok=True)
    with open(ARQUIVO_NAO_ENCONTRADOS, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        if not existe:
            writer.writerow(["NOME_PRODUTO"])
        writer.writerow([nome])
