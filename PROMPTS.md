# Documentação de Transparência e Uso de IA Generativa (`PROMPTS.md`)

**Disciplina:** Banco de Dados (Semestre 2026/2)  
**Professor:** Prof. M.Sc. Howard Roatti  
**Projeto:** Sistema de Gerenciamento e Controle de Estoque (Migração Oracle → MongoDB)  

Este documento registra os prompts utilizados pelos integrantes do grupo como apoio técnico ao desenvolvimento e adaptação do projeto da etapa relacional (C2 - Oracle) para o banco de dados não relacional **MongoDB** (C3), detalhando a ferramenta consultada, o responsável e como o grupo aplicou os resultados.

---

## 1. Parte 1 — Conexão com MongoDB e Script de Migração Oracle → MongoDB (Item 4 do Edital)

- **Fonte / Ferramenta:** Google Antigravity (Modelo Gemini)
- **Data da Consulta:** 24/11/2026
- **Integrante:** João Vitor Gera Bof (`joaovitor0101`)
- **Prompt Utilizado:**
  > *"Analise o edital do trabalho de MongoDB do professor Howard Roatti, implemente o módulo src/conexion/mongo_queries.py conectando ao MongoDB da VM (localhost:27017, banco labdatabase) via PyMongo e crie o script src/create_collections_and_data.py atendendo ao Item 4 do edital: conectar no Oracle, consultar as tabelas FORNECEDOR, PRODUTO, COMPRA e ITEM_COMPRA, criar as coleções correspondentes no MongoDB e inserir os documentos migrados."*
- **Aplicação pelo Grupo:**
  - Mantivemos o diagrama relacional (`diagrams/diagrama_relacional.png`) e as 4 classes da camada `src/model/`.
  - Criamos a classe `ConexaoMongo` com suporte ao arquivo `src/conexion/passphrase/authentication.mongo`, contagem de documentos (`count_documents`) e geração sequencial de IDs via agregação (`$max + 1`).
  - Criamos o script `src/create_collections_and_data.py` que lê os registros do Oracle com `ConexaoOracle`, normaliza os tipos de dados (tratando valores nulos/NaN) e popula as coleções `fornecedor`, `produto`, `compra` e `item_compra` no MongoDB com `insert_many`.

---

## 2. Parte 2 — Adaptação dos Controllers de Fornecedor e Produto para MongoDB

- **Fonte / Ferramenta:** Google Antigravity / ChatGPT
- **Data da Consulta:** 24/11/2026 - 27/11/2026
- **Integrante:** André Luiz Alves Bolonha (`andrebolonha`)
- **Prompt Utilizado:**
  > *"Reescreva os controllers controller_fornecedor.py e controller_produto.py substituindo as queries SQL pelos métodos nativos do PyMongo (insert_one, find, find_one, update_one e delete_one), mantendo as validações de tipos textuais, unicidade de CNPJ, checagem de colisão de IDs e verificação de documentos referenciados nas coleções filhas antes da exclusão."*
- **Aplicação pelo Grupo:**
  - Substituímos todas as instruções SQL por operações de documentos nas coleções `fornecedor` e `produto`, adicionamos o validador `_texto()` para rejeitar tipos não textuais, checagem de ID gerado duplicado e verificação de vínculos nas coleções `compra` e `item_compra` antes da remoção.

---

## 3. Parte 3 — Revisão de Compra, Item de Compra e Testes Automatizados no MongoDB

- **Fonte / Ferramenta:** ChatGPT/Codex
- **Data da Consulta:** 24/11/2026
- **Integrante:** Miguel Gomes Silveira (`Miguelgms` / `miguelgomessilveira7-cmd`)
- **Solicitações:** revisar a parte atribuída ao integrante e preparar localmente os controllers de compra e item de compra e os testes para MongoDB, seguindo o fluxo de validação utilizado na C2. Esta descrição é uma síntese dos pedidos da conversa.
- **Aplicação do apoio:** a revisão partiu das versões já publicadas pelo grupo. Foram mantidos os métodos públicos e os pipelines com `$lookup`, acrescentando verificação de colisão do ID gerado antes da inclusão e corrigindo a conversão de datas para rejeitar texto inválido após a data, preservando suporte a datas ISO e aos formatos já utilizados.
- **Testes acrescentados:** validação de datas e status, IDs gerados duplicados, alteração das associações, filtros combinados e fechamento da conexão após falha simulada de gravação. Também foram preparados dois testes opcionais com MongoDB real, para CRUD, agregação `$lookup`, referências inexistentes e bloqueio da exclusão de compra com itens.
- **Validação na VM (24/11/2026):** a suíte executou no Ubuntu da VM LabDatabase com Python 3.12 e MongoDB real em contêiner. Os 17 testes passaram, sem testes ignorados, incluindo os dois de integração de compra e item de compra. Foram confirmados CRUD, associações com `$lookup`, validação de referências, bloqueio de exclusão da compra com itens e preservação do estoque. Os bancos temporários foram removidos ao final.

### Como executar os testes

Na raiz do projeto, com o ambiente Python e as dependências de `requirements.txt` instalados:

```sh
python -m unittest discover -s tests -v
```

Para validar no MongoDB real da VM, informar em `MONGO_TEST_URI` a URI de conexão do ambiente e ativar os testes de integração:

```sh
export RUN_MONGO_INTEGRATION=1
read -r -s -p "URI do MongoDB de teste: " MONGO_TEST_URI
echo
export MONGO_TEST_URI
python -m unittest discover -s tests -v
unset RUN_MONGO_INTEGRATION MONGO_TEST_URI
```

---

## 4. Parte 4 — Relatórios com Aggregation Pipeline (`$group` e `$lookup`)

- **Fonte / Ferramenta:** Google Antigravity / ChatGPT
- **Data da Consulta:** 24/11/2026 - 26/11/2026
- **Integrante:** Arthur Gava Calil (`Arthur Gava Calil`)
- **Prompt Utilizado:**
  > *"Adapte src/reports/relatorios.py para gerar todos os relatórios do sistema diretamente no MongoDB usando pipelines de agregação ($lookup, $unwind, $group, $setDifference, $project e $sort) para sumarização de compras por fornecedor, junção de itens de compra, estoque baixo e listagens individuais de fornecedores, produtos e compras."*
- **Aplicação pelo Grupo:**
  - Implementamos os pipelines de agregação em `src/reports/relatorios.py` exibindo os resultados em `pandas.DataFrame`, utilizando `$setDifference` junto ao `$size` no relatório agrupado por fornecedor para contabilizar corretamente fornecedores com zero compras.

---

## 5. Parte 5 — Splash Screen com Contagem de Documentos e Menus

- **Fonte / Ferramenta:** Google Antigravity / ChatGPT
- **Data da Consulta:** 24/11/2026 - 28/11/2026
- **Integrante:** Kawan Wendler Goldner (`kwendlerg`)
- **Prompt Utilizado:**
  > *"Atualize src/utils/splash_screen.py e src/utils/config.py para consultar a quantidade de documentos de cada coleção no MongoDB via count_documents({}), exibindo o cabeçalho do grupo e os menus adaptados para documentos e coleções."*
- **Aplicação pelo Grupo:**
  - Atualizamos `SplashScreen._contar_documentos()` para consultar diretamente `db[colecao].count_documents({})` nas coleções `fornecedor`, `produto`, `compra` e `item_compra`, com suporte a execução direta do script e menus padronizados em `src/utils/config.py`.

---

## 6. Parte 6 — Fluxo Principal com `ConexaoMongo`, Documentação Linux e Registro de Prompts

- **Fonte / Ferramenta:** Claude (Anthropic)
- **Data da Consulta:** 28/11/2026
- **Integrante:** João Vitor Gnocchi da Cunha (`João Gnocchi5`)
- **Prompt Utilizado:**
  > *"Adapte o fluxo principal (`principal.py`) para usar `ConexaoMongo` em todas as operações, atualize a documentação de execução em Linux (README.md) e registre os prompts utilizados (PROMPTS.md)."*
- **Aplicação pelo Grupo:**
  - Revisamos `src/principal.py`, confirmando que inserção, remoção, atualização e relatórios usam a mesma instância de `ConexaoMongo` (repassada aos controllers, ao `Relatorio` e à `SplashScreen`).
  - Acrescentamos funções auxiliares de leitura (`ler_inteiro`, `ler_decimal` e `ler_data`) que exibem mensagens claras quando o usuário digita um valor inválido, e o tratamento de `Ctrl+C` para encerrar o programa sem exibir traceback.
  - Reescrevemos a seção de execução no Linux do `README.md`, incluindo pré-requisitos, verificação do MongoDB, variáveis de ambiente de conexão, execução dos testes e tabela de problemas comuns.
