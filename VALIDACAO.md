# Relatório de validação da versão complementar

## Verificações realizadas no ambiente de preparação

- Compilação sintática de todos os módulos Python (`compileall`): OK.
- Modelos ORM: mapeamentos SQLAlchemy e relacionamentos configurados; criação de tabelas em SQLite em memória: OK.
- Script `database.sql`: executado em SQLite em memória; nove tabelas de negócio, dados de exemplo, `PRAGMA integrity_check` = ok e `PRAGMA foreign_key_check` sem violações.
- Serviços: exercitados com SQLAlchemy real e um adaptador local de teste para substituir a integração Flask ausente. Criação de usuário, curso, disciplina, vínculos, questões, avaliação e template; atualização das associações; listagens; bloqueios de exclusão e validação de valor; remoção de avaliação: OK no fluxo simulado.
- PDF: geração real pelo ReportLab com dois templates e decodificação do Base64: OK no fluxo simulado. A geração foi validada fora do fluxo HTTP; não há PDFs prontos incluídos neste pacote.
- Coleção Postman: arquivo JSON com 32 requisições, não executadas neste ambiente.

## Pendente antes de entregar

- Instalar as dependências, configurar `.env` e executar `python -m pytest -v`. A tentativa de coleta de testes HTTP falhou com `ModuleNotFoundError: No module named 'flask'`; a instalação de dependências não foi possível no ambiente de preparação. Não há confirmação de aprovação dos testes HTTP.
- Executar a coleção Postman num banco de demonstração, incluindo login, JWT, controle de acesso, paginação, geração e abertura do PDF.
- Revisar o código em grupo e confirmar com o professor se o formato de template JSON e o PDF em Base64 são aceitáveis. Foram adotados porque o enunciado não especifica o formato de template e exige tráfego JSON.
- Revisar as decisões de implementação descritas no README e adaptar conforme as orientações do professor.

O repositório original não foi modificado. O pacote foi reconstruído com base nos arquivos lidos do repositório e nos enunciados, preservando os contratos principais das rotas de usuário, mas não é uma cópia byte a byte do GitHub.
