"""
Script de criação das coleções no MongoDB e migração dos dados do Oracle (C2 -> C3).
Atende ao Item 4 (migração a partir das tabelas do Oracle) e Item 5 do edital.
"""

from datetime import date, datetime
import math
import os
import sys
from pathlib import Path

DIRETORIO_SRC = Path(__file__).resolve().parent
DIRETORIO_RAIZ = DIRETORIO_SRC.parent
if str(DIRETORIO_SRC) not in sys.path:
    sys.path.insert(0, str(DIRETORIO_SRC))
if str(DIRETORIO_RAIZ) not in sys.path:
    sys.path.insert(0, str(DIRETORIO_RAIZ))

from conexion.mongo_queries import ConexaoMongo
from conexion.oracle_queries import ConexaoOracle

COLECOES = ("fornecedor", "produto", "compra", "item_compra")

# Carga reserva usada somente quando o Oracle nao esta acessivel.
# Espelha exatamente sql/inserting_samples_estoque.sql, para que o MongoDB
# fique com os mesmos dados nos dois cenarios (migracao real ou reserva).
DADOS_INICIAIS_PADRAO = {
    "fornecedor": [
        {"id_fornecedor": 1, "nome": "Distribuidora Alfa Ltda", "cnpj": "11222333000101",
         "telefone": "2733331001", "email": "contato@alfa.com.br"},
        {"id_fornecedor": 2, "nome": "Suprimentos Beta S.A.", "cnpj": "44555666000102",
         "telefone": "1140028922", "email": "vendas@beta.com.br"},
        {"id_fornecedor": 3, "nome": "Atacado Gama Comercio", "cnpj": "77888999000103",
         "telefone": "2132225050", "email": "comercial@gama.com.br"},
    ],
    "produto": [
        {"id_produto": 1, "nome": "Teclado USB Padrao", "descricao": "Teclado ABNT2 com fio",
         "preco_venda": 59.90, "estoque_atual": 20, "estoque_minimo": 10},
        {"id_produto": 2, "nome": "Mouse Optico", "descricao": "Mouse USB 1200 DPI",
         "preco_venda": 35.00, "estoque_atual": 5, "estoque_minimo": 10},
        {"id_produto": 3, "nome": "Monitor LED 24", "descricao": "Monitor Full HD HDMI",
         "preco_venda": 750.00, "estoque_atual": 8, "estoque_minimo": 5},
        {"id_produto": 4, "nome": "Cabo HDMI 2m", "descricao": "Cabo de video alta velocidade",
         "preco_venda": 25.00, "estoque_atual": 3, "estoque_minimo": 8},
    ],
    "compra": [
        {"id_compra": 1, "id_fornecedor": 1, "data_compra": "2026-10-10", "status": "CONCLUIDA"},
        {"id_compra": 2, "id_fornecedor": 2, "data_compra": "2026-10-15", "status": "CONCLUIDA"},
        {"id_compra": 3, "id_fornecedor": 3, "data_compra": "2026-10-20", "status": "PENDENTE"},
    ],
    "item_compra": [
        {"id_item": 1, "id_compra": 1, "id_produto": 1, "quantidade": 20, "preco_unitario": 35.00},
        {"id_item": 2, "id_compra": 1, "id_produto": 2, "quantidade": 10, "preco_unitario": 18.00},
        {"id_item": 3, "id_compra": 2, "id_produto": 3, "quantidade": 8, "preco_unitario": 520.00},
        {"id_item": 4, "id_compra": 3, "id_produto": 4, "quantidade": 15, "preco_unitario": 12.00},
    ],
}


def _texto_opcional(valor):
    """Converte NULL/NaN vindos de DataFrame do Pandas em None e limpa espaços."""
    if valor is None:
        return None
    if isinstance(valor, float) and math.isnan(valor):
        return None
    texto = str(valor).strip()
    if not texto or texto.lower() == "nan":
        return None
    return texto


def criar_colecoes(mongo: ConexaoMongo, recriar_se_existir: bool = True):
    """Cria as 4 coleções no MongoDB (apagando versões anteriores se recriar_se_existir=True)."""
    print("\n=== [1/3] CRIANDO COLEÇÕES NO MONGODB ===")
    try:
        db = mongo.conectar()
        existentes = db.list_collection_names()
        for colecao in COLECOES:
            if colecao in existentes:
                if recriar_se_existir:
                    db.drop_collection(colecao)
                    db.create_collection(colecao)
                    print(f"[OK] Coleção '{colecao}' recriada do zero.")
                else:
                    print(f"[INFO] Coleção '{colecao}' já existe (mantida).")
            else:
                db.create_collection(colecao)
                print(f"[OK] Coleção '{colecao}' criada com sucesso.")
    finally:
        mongo.desconectar()


def _normalizar_documento(colecao: str, doc: dict) -> dict:
    """Garante tipos nativos consistentes (int, float, strings limpas e data YYYY-MM-DD)."""
    if colecao == "fornecedor":
        return {
            "id_fornecedor": int(doc["id_fornecedor"]),
            "nome": str(doc["nome"]).strip(),
            "cnpj": str(doc["cnpj"]).strip(),
            "telefone": _texto_opcional(doc.get("telefone")),
            "email": _texto_opcional(doc.get("email")),
        }
    if colecao == "produto":
        return {
            "id_produto": int(doc["id_produto"]),
            "nome": str(doc["nome"]).strip(),
            "descricao": _texto_opcional(doc.get("descricao")),
            "preco_venda": round(float(doc["preco_venda"]), 2),
            "estoque_atual": int(doc["estoque_atual"]),
            "estoque_minimo": int(doc["estoque_minimo"]),
        }
    if colecao == "compra":
        valor_data = doc["data_compra"]
        if isinstance(valor_data, (datetime, date)):
            data_str = valor_data.strftime("%Y-%m-%d")
        else:
            data_str = str(valor_data).strip()[:10]
        return {
            "id_compra": int(doc["id_compra"]),
            "id_fornecedor": int(doc["id_fornecedor"]),
            "data_compra": data_str,
            "status": str(doc["status"]).strip().upper(),
        }
    if colecao == "item_compra":
        return {
            "id_item": int(doc["id_item"]),
            "id_compra": int(doc["id_compra"]),
            "id_produto": int(doc["id_produto"]),
            "quantidade": int(doc["quantidade"]),
            "preco_unitario": round(float(doc["preco_unitario"]), 2),
        }
    return doc


def extrair_dados_do_oracle() -> dict:
    """
    Item 4 (I e II): Conecta ao banco relacional Oracle e extrai os registros
    pré-cadastrados das tabelas FORNECEDOR, PRODUTO, COMPRA e ITEM_COMPRA.
    Caso o Oracle esteja conectado mas as tabelas da C2 ainda não tenham sido criadas,
    cria e popula as tabelas automaticamente antes de extrair.
    """
    oracle = ConexaoOracle(permite_escrita=True)
    try:
        oracle.consultar("SELECT COUNT(1) total FROM FORNECEDOR")
    except Exception as erro:
        if "ORA-00942" in str(erro):
            print("[INFO] Tabelas da C2 ainda não existiam no Oracle; criando estrutura inicial no Oracle...")
            from create_tables_and_records import criar_estrutura_banco, inserir_dados_iniciais
            caminho_ddl = os.path.join(str(DIRETORIO_RAIZ), "sql", "create_tables_estoque.sql")
            caminho_dml = os.path.join(str(DIRETORIO_RAIZ), "sql", "inserting_samples_estoque.sql")
            criar_estrutura_banco(oracle, caminho_ddl)
            inserir_dados_iniciais(oracle, caminho_dml)
        else:
            raise

    dados_extraidos = {}
    for colecao in COLECOES:
        tabela_oracle = colecao.upper()
        df = oracle.consultar(f"SELECT * FROM {tabela_oracle} ORDER BY 1")
        registros = df.to_dict(orient="records")
        dados_extraidos[colecao] = [_normalizar_documento(colecao, r) for r in registros]
    return dados_extraidos


def migrar_e_inserir_documentos(mongo: ConexaoMongo):
    """
    Tenta extrair os registros das tabelas do Oracle (Item 4 do Edital).
    Caso o Oracle não esteja ativo, utiliza a carga inicial padrão (Item 5).
    """
    print("\n=== [2/3] EXTRAINDO DADOS DO ORACLE E INSERINDO NO MONGODB ===")
    try:
        dados = extrair_dados_do_oracle()
        total_oracle = sum(len(lista) for lista in dados.values())
        if total_oracle == 0:
            print("[AVISO] As tabelas do Oracle estão vazias. Utilizando registros iniciais padrão.")
            dados = DADOS_INICIAIS_PADRAO
        else:
            print("[OK] Dados extraídos com sucesso diretamente do banco relacional Oracle!")
    except Exception as erro:
        print(f"[AVISO] Serviço Oracle indisponível no momento ({erro}).")
        print("[INFO] Inserindo os documentos iniciais do projeto diretamente no MongoDB...")
        dados = DADOS_INICIAIS_PADRAO

    try:
        db = mongo.conectar()
        for colecao in COLECOES:
            documentos = [_normalizar_documento(colecao, d) for d in dados.get(colecao, [])]
            if documentos:
                db[colecao].insert_many(documentos)
            print(f"[OK] {len(documentos)} documento(s) inserido(s) na coleção '{colecao}'.")
    finally:
        mongo.desconectar()


def validar_colecoes_mongodb(mongo: ConexaoMongo):
    """Exibe a contagem final de documentos em cada coleção criada no MongoDB."""
    print("\n=== [3/3] VALIDANDO DOCUMENTOS GRAVADOS NO MONGODB ===")
    for colecao in COLECOES:
        total = mongo.contar_documentos(colecao)
        print(f"-> Coleção '{colecao}': {total} documento(s) cadastrado(s).")


def inicializar_mongodb():
    mongo = ConexaoMongo(permite_escrita=True)
    print(f"Testando conexão com MongoDB em {mongo.host}:{mongo.porta} (banco: {mongo.nome_banco})...")
    try:
        mongo.conectar()
        mongo.desconectar()
        print("[OK] Conexão com o MongoDB estabelecida com sucesso!")
    except Exception as erro:
        print(f"[ERRO DE CONEXÃO] Não foi possível conectar ao MongoDB:\n{erro}")
        sys.exit(1)

    criar_colecoes(mongo, recriar_se_existir=True)
    migrar_e_inserir_documentos(mongo)
    validar_colecoes_mongodb(mongo)
    print("\nColeções criadas e documentos populados no MongoDB com sucesso!\n")


if __name__ == "__main__":
    inicializar_mongodb()
