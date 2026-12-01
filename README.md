# TDE Backend — Sistema de Gestão de Avaliações (TDE1 + TDE2 + AV2)

Versão complementar para estudo e revisão pela equipe, baseada no repositório original `JoemersonMaia/Tde-Backend` (branch main, commit `8b88f35d31fdcc8592f9992f8ffc13366553f7c9`) e nos dois enunciados de Programação Backend da UNIFAN. Mantém Python, Flask, SQLAlchemy, SQLite, JWT, os nomes dos campos e as rotas principais de usuários. Não foi publicada no repositório original. Não há frontend porque o professor não o exige.

## 1. Rodar no Windows (PowerShell / terminal do VS Code)

Use Python 3.12, extraia o ZIP e abra a pasta `Tde-Backend-complementado` no VS Code. Execute os comandos abaixo, um de cada vez:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Copie a chave aleatória impressa para `JWT_SECRET_KEY=` no arquivo `.env`. O `.env` não deve ir para o GitHub. O `DATABASE_URL` já está configurado no modelo para SQLite, com o banco em `instance/database.db`. A senha padrão de reset é parametrizada em `SENHA_PADRAO_RESET`; altere a senha antes de usar dados reais.

```powershell
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe app.py
```

Abra o Postman e use `http://127.0.0.1:5000`. Para importar a coleção, selecione Import e o arquivo `postman_collection.json`. Execute a pasta de demonstração de cima para baixo, pois as requisições usam IDs e tokens retornados pelas anteriores. Se preferir o Python global, substitua `.\.venv\Scripts\python.exe` por `python` quando o ambiente virtual estiver ativado.

Linux/macOS: `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements.txt`, `cp .env.example .env`. Gere a chave com `python -c "import secrets; print(secrets.token_hex(32))"`, configure o `.env` e execute `python seed.py`, `python -m pytest -v`, `python app.py`.

### Banco de dados

O `seed.py` popula as tabelas criadas automaticamente pelo SQLAlchemy. Alternativamente, para cumprir a entrega SQL, `database.sql` cria as nove tabelas e insere dados fictícios, incluindo uma avaliação e dois templates. Use o SQL em um banco NOVO; não execute os dois métodos de povoamento no mesmo banco. O comando abaixo cria `instance/database.db` a partir do SQL, se o arquivo ainda não existir:

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3,pathlib; p=pathlib.Path('instance/database.db'); p.parent.mkdir(exist_ok=True); assert not p.exists(), 'Banco já existe: faça backup'; c=sqlite3.connect(p); c.executescript(pathlib.Path('database.sql').read_text(encoding='utf-8')); c.close()"
```

Use uma cópia nova do banco para a apresentação. Se já houver um banco da versão anterior, faça backup; `create_all()` não é um mecanismo de migração e não altera tabelas existentes. Não sobrescreva dados reais. Configuração de banco e credenciais de JWT vêm exclusivamente do ambiente.

### Usuários fictícios de teste

| E-mail | Senha | Tipo |
|---|---|---|
| admin@email.com | admin123 | admin |
| joao@email.com | autor123 | autor |
| maria@email.com | autor456 | autor |

O seed associa os três a um curso e uma disciplina. As senhas acima são apenas para demonstração; no banco ficam hashes scrypt, não senhas em texto puro. O exemplo `.env` usa a senha de reset `Trocar123!`.

## 2. Arquitetura e relacionamentos

- `app.py`: factory Flask, registro de blueprints, erros JSON e criação de tabelas.
- `config.py`: variáveis de ambiente.
- `routes/`: endpoints, métodos HTTP e decorator JWT.
- `controllers/`: recebe JSON, chama o serviço, serializa a resposta.
- `services/`: regras de negócio, permissões, validação de associações, persistência e geração do PDF.
- `models/`: entidades e tabelas associativas do SQLAlchemy.
- `utils/`: autenticação, exceções, validação e paginação diretamente no banco.
- `templates_pdf/`: exemplos de arquivos JSON usados como layouts de avaliações.
- `tests/`: testes de API com SQLite em memória.

Fluxo: cliente HTTP → rota → autenticação JWT → controller → service → model → SQLite → resposta JSON. O login chama AuthService diretamente.

Usuário ↔ Curso (N:N via `usuario_cursos`); Usuário ↔ Disciplina (N:N via `usuario_disciplinas`); Curso → Disciplina (1:N); Usuário → Questão e Avaliação (1:N); Disciplina → Questão e Avaliação (1:N); Avaliação ↔ Questão (N:N via `avaliacao_questoes`, que contém valor e ordem). Template é selecionado pelo autor na geração do documento.

## 3. Endpoints

Todos os endpoints de negócio, exceto `POST /login`, requerem o header `Authorization: Bearer TOKEN`. JSON é utilizado para entrada e saída, inclusive no PDF (Base64). Os campos de paginação são `?pagina=1&limite=10`, com limite de 1 a 100. Retorno: coleção nomeada, `pagina`, `limite`, `total`, `total_paginas`, `tem_proxima`, `tem_anterior`. O SQLAlchemy usa LIMIT/OFFSET e COUNT no banco, em vez de fatiar uma lista em memória.

### Usuários

| Método | Rota | Permissão |
|---|---|---|
| POST | /login | Público |
| GET | / | Autenticado |
| POST | /usuarios | Admin |
| GET | /usuarios | Admin, paginado |
| PUT | /usuarios/{id} | Próprio usuário (inclui redefinição de senha) |
| DELETE | /usuarios/{id} | Admin; usuário sem questões/avaliações |
| POST | /usuarios/{id}/reset-senha | Admin (outro usuário) |
| PUT | /usuarios/{id}/cursos | Admin |
| PUT | /usuarios/{id}/disciplinas | Admin |

Corpos de exemplo:

```json
{"email":"admin@email.com","senha":"admin123"}
```

```json
{"email":"novo@email.com","nome":"Novo Autor","tipo":"autor","senha":"autor789"}
```

```json
{"senha_atual":"autor123","senha_nova":"Nova123!"}
```

Associações: `{"curso_ids":[1,2]}` e `{"disciplina_ids":[1,2]}`. O PUT substitui a lista anterior; `[]` remove todos os vínculos daquela categoria. Reset não recebe corpo: lê a senha padrão da configuração.

### Cursos e disciplinas

| Método | Rota | Permissão |
|---|---|---|
| POST | /cursos | Admin |
| GET | /cursos | Qualquer autenticado, paginado |
| PUT | /cursos/{id} | Admin |
| DELETE | /cursos/{id} | Admin, sem dependências |
| POST | /disciplinas | Admin |
| GET | /disciplinas | Qualquer autenticado, paginado |
| GET | /cursos/{id}/disciplinas | Qualquer autenticado, paginado |
| PUT | /disciplinas/{id} | Admin |
| DELETE | /disciplinas/{id} | Admin, sem dependências |

```json
{"nome":"ADS","descricao":"Curso de tecnologia","formato":"presencial"}
```

```json
{"nome":"Backend","descricao":"APIs REST","carga_horaria":80,"turno":"noturno","curso_id":1}
```

Formatos aceitos: `presencial`, `ead`, `semi-presencial`. Turnos: `vespertino`, `noturno`. Também é possível filtrar `GET /disciplinas?curso_id=1`.

### Questões

| Método | Rota | Permissão |
|---|---|---|
| POST | /questoes | Autor vinculado à disciplina |
| PUT | /questoes/{id} | Autor da questão ou admin |
| DELETE | /questoes/{id} | Autor da questão ou admin, se nunca utilizada |
| GET | /disciplinas/{id}/questoes | Usuário vinculado à disciplina, paginado |

Questão aberta:

```json
{"tipo":"aberta","dificuldade":"media","descricao":"Explique o MVC.","disciplina_id":1}
```

Questão de múltipla escolha:

```json
{"tipo":"multipla_escolha","dificuldade":"facil","descricao":"Qual método cria um recurso?","disciplina_id":1,"quantidade_opcoes":3,"opcoes":["GET","POST","DELETE"],"resposta_correta":2}
```

Dificuldades: `facil`, `media`, `dificil`. A posição da alternativa correta começa em 1. A quantidade declarada precisa coincidir com o tamanho da lista. Questões usadas em avaliações não podem ser apagadas, mesmo após a exclusão da avaliação. Para preservar a consistência, questões atualmente associadas não podem mudar de tipo ou disciplina.

### Avaliações (AV2)

| Método | Rota | Permissão |
|---|---|---|
| POST | /avaliacoes | Autor vinculado à disciplina |
| PUT | /avaliacoes/{id} | Próprio autor ou admin |
| DELETE | /avaliacoes/{id} | Próprio autor ou admin |
| PUT | /avaliacoes/{id}/questoes | Próprio autor ou admin |
| GET | /avaliacoes | Admin, paginado |
| GET | /avaliacoes/disciplina/{id} | Admin, paginado |
| GET | /avaliacoes/autor/{id} | Próprio autor ou admin, paginado |
| GET | /avaliacoes/disciplina/{disciplina_id}/autor/{autor_id} | Próprio autor ou admin, paginado |
| POST | /avaliacoes/{id}/pdf | Exclusivamente próprio autor |

Filtros equivalentes: `/avaliacoes?disciplina_id=1&autor_id=2&pagina=1&limite=10`. Um autor só pode consultar listagens com o próprio `autor_id`.

Exemplo de criação (substitua IDs pelos existentes no seu banco):

```json
{
  "curso_id":1,"disciplina_id":1,"semestre":"2026.2","docente":"João Silva",
  "data_avaliacao":"2026-12-01","tipo":"AV2","valor":10,
  "quantidade_multipla_escolha":1,"quantidade_abertas":1,
  "questoes":[{"questao_id":1,"valor":4},{"questao_id":2,"valor":6}]
}
```

`data_elaboracao` é opcional e usa a data atual se omitida. Os 12 tipos previstos no enunciado são aceitos: AV1, AV2 e FINAL, cada um sem sufixo ou com `-SEGUNDA-CHAMADA`, `-ADAPTADA`, `-ADAPTADA-SEGUNDA-CHAMADA`. IDs das questões precisam existir e pertencer à disciplina. O número de associações de cada tipo precisa coincidir com as quantidades declaradas. A avaliação não aceita questões repetidas. A criação exige as questões no mesmo JSON para não persistir uma avaliação inconsistente. A alteração da associação usa PUT e pode atualizar simultaneamente quantidades e valor:

```json
{"questoes":[{"questao_id":1,"valor":5},{"questao_id":2,"valor":5}]}
```

A autoria é atribuída pelo JWT. O campo `docente` é o nome exibido na prova, não o controle de permissão. O autor_id é imutável. As questões recebem valor individual; por decisão de consistência, a soma deve ser igual ao valor total da avaliação.

### Templates e PDF

| Método | Rota | Permissão |
|---|---|---|
| POST | /templates | Admin |
| GET | /templates | Qualquer autenticado, paginado |
| PUT | /templates/{id} | Admin |
| DELETE | /templates/{id} | Admin |

Exemplo de cadastro de arquivo de template (conteúdo JSON enviado e persistido com nome do arquivo, não código executável):

```json
{"nome":"Clássico","nome_arquivo":"classico.json","configuracao":{"instituicao":"UNIFAN","titulo":"Avaliação acadêmica","rodape":"Boa prova!","cor":"#233B55","tamanho_fonte":11,"linhas_abertas":4}}
```

Os arquivos `templates_pdf/classico.json` e `templates_pdf/adaptado.json` fornecem os conteúdos de exemplo. O cadastro armazena o conteúdo do arquivo no banco para permitir criação, edição e exclusão transacionais e impedir caminhos arbitrários. O ReportLab aplica título, instituição, fonte, cor, rodapé e quantidade de linhas de resposta do template selecionado. A prova inclui os dados da avaliação, questões, alternativas e espaços para resposta, sem gabarito. O enunciado não exige formato específico de template; foi adotado JSON para respeitar o tráfego JSON.

Para gerar: envie `POST /avaliacoes/1/pdf` autenticado como o autor da avaliação, com `{"template_id":1}`. Retorno JSON: `nome_arquivo`, `mime_type`, `template_id`, `pdf_base64`. Salve o corpo JSON da resposta como `resposta_pdf.json` e execute:

```powershell
.\.venv\Scripts\python.exe salvar_pdf.py resposta_pdf.json
```

Isso decodifica e grava o PDF. O formato Base64 evita contrariar o requisito de que toda comunicação use JSON.

## 4. Status HTTP

200 sucesso; 201 recurso criado; 400 dados inválidos; 401 autenticação inválida/ausente/expirada; 403 sem permissão; 404 recurso inexistente; 409 conflito de integridade; 405 método não permitido; 413 corpo excessivo; 500 erro interno. Erros retornam JSON com a chave `erro`.

## 5. Validação e limitações

Foram verificadas a compilação sintática dos módulos Python, a geração de DDL pelos modelos SQLAlchemy, a integridade e chaves estrangeiras do script em SQLite e o mapeamento de relacionamentos. Também foi exercitado um fluxo de criação de curso, disciplina, usuário, vínculos, questões, avaliação, atualização da associação, filtros e bloqueios de exclusão usando SQLAlchemy real com um adaptador de teste, sem Flask. O serviço ReportLab gerou PDFs com os dois templates de exemplo. A execução HTTP completa depende de Flask, Flask-SQLAlchemy e Werkzeug, indisponíveis no ambiente em que este pacote foi preparado. A instalação de dependências também não foi possível nesse ambiente. **A equipe deve executar `python -m pytest -v` e testar a coleção antes de entregar.** Não confunda testes escritos com testes aprovados.

Decisões que o professor deixou a cargo da equipe: endpoints e status HTTP, associações administradas pelo perfil admin, nomes padronizados dos enums, associação completa/atômica de questões, valor total igual à soma, templates JSON com conteúdo no banco, PDF em Base64, IDs imutáveis de autoria, bloqueio de autoexclusão de admin. A aplicação é acadêmica: não contém recuperação por e-mail, revogação de sessões, migrações versionadas, rate limiting ou deploy de produção. O reset de senha não revoga automaticamente tokens JWT já emitidos.

**Importante:** compreenda e revise o código com os integrantes da equipe. O professor avalia o domínio individual e os enunciados alertam sobre incompatibilidade autoral. Esta versão é uma base de estudo e complemento a validar e adaptar, não uma garantia de nota ou de aprovação.
