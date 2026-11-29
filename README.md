# Sistema de Gerenciamento de Estoque (MongoDB)

Trabalho desenvolvido para a disciplina de **Banco de Dados (2026/2)** do professor **Howard Roatti**.

O projeto consiste em um sistema em terminal feito em **Python** integrado ao banco de dados não relacional **MongoDB** (reutilizando e migrando a estrutura do trabalho anterior em Oracle), gerenciando as coleções `fornecedor`, `produto`, `compra` e `item_compra`.

## Integrantes

- Arthur Gava Calil
- André Luiz Alves Bolonha
- Miguel Gomes
- Kawan Wendler Goldner
- João Vitor Gnocchi da Cunha
- João Vitor Gera Bof

## Vídeo de Demonstração

Link do YouTube: [inserir link do vídeo aqui]

## Diagrama Relacional

![Diagrama Relacional](diagrams/diagrama_relacional.png)

## Passo a Passo para Rodar no Linux (VM da Disciplina)

> Testado para Ubuntu (VM LabDatabase) com Python 3 e MongoDB na porta `27017`.

### Pré-requisitos

- Python 3.10+ com `venv` e `pip` (`sudo apt install python3 python3-venv python3-pip`)
- MongoDB ativo em `localhost:27017` (banco `labdatabase`)
- Oracle ativo **apenas** para a migração inicial dos dados (passo 3)

### 1. Iniciar os bancos na VM (MongoDB e Oracle)

Abra o terminal na VM e garanta que os serviços/containers estejam rodando:

```bash
docker start $(docker ps -aq)
```

*(Caso o MongoDB rode como serviço nativo na VM: `sudo systemctl start mongod`).*

Para conferir se o MongoDB está de pé:

```bash
docker ps                      # o container do MongoDB deve aparecer como "Up"
# ou, em instalação nativa:
sudo systemctl status mongod
```

### 2. Clonar o repositório e instalar as dependências

```bash
git clone https://github.com/joaovitor0101/SistemaDeGerenciamentoDeEstoque-MongoDB-C3.git
cd SistemaDeGerenciamentoDeEstoque-MongoDB-C3

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Criar as coleções no MongoDB e migrar os registros

Entre na pasta `src` e execute o script que conecta no Oracle, extrai os registros das tabelas da etapa anterior, cria as 4 coleções no MongoDB (`fornecedor`, `produto`, `compra` e `item_compra`) e insere os documentos:

```bash
cd src
python3 create_collections_and_data.py
```

### 4. Iniciar o programa

Ainda na pasta `src`, execute o arquivo principal:

```bash
python3 principal.py
```

O `principal.py` também pode ser executado a partir da raiz do projeto (`python3 src/principal.py`). Todas as operações (inserir, remover, atualizar e relatórios) passam pela classe `ConexaoMongo` (`src/conexion/mongo_queries.py`).

### Configuração da conexão (opcional)

Por padrão o sistema conecta em `localhost:27017`, banco `labdatabase`, lendo usuário e senha de `src/conexion/passphrase/authentication.mongo`. Se o ambiente for diferente, defina variáveis de ambiente antes de iniciar o programa:

```bash
export MONGO_HOST=localhost
export MONGO_PORT=27017
export MONGO_DB=labdatabase
export MONGO_USER=seu_usuario
export MONGO_PASSWORD=sua_senha
# ou, alternativamente, uma URI completa:
# export MONGO_URI="mongodb://usuario:senha@localhost:27017/"
```

### Executar os testes

Na raiz do projeto, com o ambiente virtual ativo:

```bash
python3 -m unittest discover -s tests -v
```

### Problemas comuns

| Sintoma | Causa provável | Solução |
|---|---|---|
| `Erro ao conectar ao banco de dados MongoDB` | Serviço/container parado | `docker start $(docker ps -aq)` ou `sudo systemctl start mongod` |
| Falha de autenticação | Usuário/senha diferentes do padrão | Ajustar `authentication.mongo` ou as variáveis `MONGO_USER` / `MONGO_PASSWORD` |
| `ModuleNotFoundError` | Ambiente virtual não ativado | `source .venv/bin/activate` e `pip install -r requirements.txt` |
| Contagem zerada no menu | Migração ainda não executada | Rodar o passo 3 (`create_collections_and_data.py`) |

## Funcionamento do Sistema

Ao iniciar, o programa mostra na tela os nomes do grupo e a contagem atual de documentos em cada coleção do MongoDB, junto com as opções do menu:

- **1 - Relatórios:** exibe os relatórios do sistema consultando o MongoDB com pipelines de agregação (`$group` para compras por fornecedor, `$lookup` para itens de compra, produtos com estoque baixo e listagens individuais de fornecedores, produtos e compras).
- **2 - Inserir Documentos:** cadastra novos documentos nas coleções.
- **3 - Remover Documentos:** apaga um documento pelo ID após confirmação (verificando se há documentos filhos vinculados em outras coleções).
- **4 - Atualizar Documentos:** altera os dados de um documento existente e mostra na tela o resultado atualizado.
- **5 - Sair:** fecha o sistema.
