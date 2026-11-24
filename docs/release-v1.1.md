# Release v1.1

## Novidades
- Login e sessão com Flask-Login.
- Perfis de estudante e moderador.
- Atualização e exclusão de relatos.
- Controle de acesso por proprietário ou moderador.
- Hash de senha com Werkzeug.
- Proteção CSRF com Flask-WTF.
- Cabeçalhos básicos de segurança HTTP.
- Migração automática para bancos SQLite existentes.
- Testes de login e autorização.

## Recursos anteriores mantidos
- API REST versionada em `/api/v1`.
- Interface responsiva.
- Busca e filtros por curso, semestre, estado e área.
- Persistência SQLite com SQLAlchemy.
- Dados demonstrativos por seed.

## Validação
- Python 3.12 ou 3.14 em ambiente virtual.
- 18 testes automatizados.
- GitHub Actions em push e pull request.

## Contas demonstrativas
- `estudante` / `Estudante@123`
- `moderador` / `Moderador@123`

## Próximas melhorias
- Auditoria das alterações.
- Validação real com usuários documentada.
- Moderação e denúncia de conteúdo.
- Docker e banco externo.
