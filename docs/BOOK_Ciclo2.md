# Book — Escopo do Campus

## 1. Problema
Estudantes precisam escolher ou acompanhar disciplinas sem uma visão concreta da dinâmica real das aulas. O relato acadêmico anonimizado pode reduzir essa incerteza.

## Ficha 1 — Usuários
- Público principal: estudantes do CEUB.
- Usuários secundários: moderadores que validam conteúdo.

## Ficha 2 — Dor observada
Relatos são dispersos em conversas e não oferecem busca estruturada por curso, matéria ou área de interesse.

## Ficha 3 — Hipótese principal
Se os estudantes puderem publicar e consultar relatos estruturados, reduzirão a dificuldade de antecipar a rotina acadêmica.

## Ficha 4 — Hipóteses mensuráveis
- H1: pelo menos 80% das ações de publicação concluídas terão campos válidos.
- H2: busca por curso, semestre, estado e área retornará os relatos correspondentes.
- H3: um relato criado por uma conta autenticada persistirá após reiniciar o servidor.
- H4: usuários sem autorização não poderão editar nem excluir relatos de terceiros.

## Ficha 5 — Riscos
- Conteúdo impróprio ou identificação indevida.
- Dados fictícios interpretados como oficiais.
- Uso indevido da API.
- Persistência local limitando escalabilidade.

## Ficha 6 — Backlog
- V1.0: publicar, listar, filtrar e persistir relatos.
- V1.1: login, perfis, edição, exclusão e segurança.
- V1.2: moderação do conteúdo e auditoria.
- V2.0: banco de produção, API autenticada e observabilidade.

## Fichas 7 a 10 — Escopo e critérios
- Dentro do MVP: publicação, consulta, filtros, persistência, regras e testes.
- Fora do MVP inicial: comentários, reputação, notificações e aplicativo móvel.
- Critério de pronto: testes verdes, dados persistentes e defesa reproducível.

## Ficha 11 — Modelo mínimo
Entidades: `Usuario` e `Relato`; relação opcional entre autor e relato.

## Ficha 12 — Incremento 1
Implementado: interface, API REST, persistência e validação isolada.
Decisão: GO para evolução, pois o fluxo básico roda e os testes passaram.

## Ficha 13 — Histórias
- Como estudante, quero publicar um relato para ajudar futuros estudantes.
- Como visitante, quero filtrar relatos para encontrar experiências relevantes.
- Como autor, quero editar meu relato.
- Como moderador, quero excluir conteúdo impróprio.

## Ficha 14 — Arquitetura
Interface HTML/JavaScript → API Flask `/api/v1` → regra de negócio `servicos.py` → SQLAlchemy → SQLite.

## Ficha 15 — ADR
Decisões registradas em `docs/adr/`, incluindo isolamento da validação em serviço puro.

## Ficha 16 — Incremento 2
Implementado: autenticação, perfis, edição, exclusão, CSRF e cabeçalhos de segurança.
Decisão: GO para v1.1 após 18 testes verdes.

## Ficha 17 — Evidências de qualidade
- Testes unitários de regras.
- Testes de integração web.
- Testes de API e autorização.
- Pipeline GitHub Actions em cada push e pull request.

## Ficha 18 — Validação com usuários
Adicionar nesta entrega pelo menos três registros anônimos de estudantes: objetivo, tarefa executada, tempo, erro observado, impressão e mudança no backlog.

## Ficha 19 — Reprodução
O README explica criação do ambiente, instalação, variável `SECRET_KEY`, execução, banco, seed e testes.

## Ficha 20 — Defesa
Apresentar: usuário, dor, hipótese, arquitetura, incremento, segurança, persistência, testes, reprodução e justificativa das decisões.

## Incremento v2.0
- Comentários permitem perguntas e complementações.
- Campo de pergunta possui filtro exclusivo.
- Campos “Outro” evitam exclusão de opções não previstas.
- Uma imagem por relato amplia evidência visual.
- PT, EN e ES aproximam o produto de públicos diversos.
- Hash scrypt, bloqueio temporário, upload validado e audit log reforçam segurança.
- Evidências: 23 testes, ADR-003, release-v2.0 e LOG_MUDANCAS.
