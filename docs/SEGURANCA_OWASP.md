# Evidência de segurança — OWASP

## Controles implementados

| Risco OWASP | Controle na v1.1 | Evidência |
|---|---|---|
| Entrada não confiável | Validação de campos, estados, HTML e limites | `servicos.py`, `tests/test_servicos.py` |
| A01 Broken Access Control | Autor ou moderador controla alteração/exclusão | `api.py`, testes de autorização |
| A02 Identification and Authentication Failures | Hash de senha Werkzeug e Flask-Login | `models.py`, `/login` |
| A03 Injection | ORM parametrizado e filtros SQLAlchemy | `api.py`, `models.py` |
| A04 Insecure Design | Regras separadas de HTTP e persistência | `servicos.py`, ADR |
| A05 Security Misconfiguration | Cabeçalhos, CSRF e debug desativado | `app.py`, `config.py` |
| A07 XSS | Escape no JavaScript e bloqueio de HTML no servidor | `index.html`, `servicos.py` |
| A09 Logging and Monitoring | Próxima evolução: trilha de auditoria | Plano da v1.2 |

## Antes e depois

- Antes da v1.1: API aceitava criação pública e não possuía alteração com autorização.
- Depois da v1.1: login por perfil, hash de senha, CSRF, controles de acesso, cabeçalhos de segurança e testes de autorização.

## Limitações conhecidas

- SQLite não substitui banco de produção em carga concorrente.
- Não há auditoria de todas as ações moderadas.
- Não há limite de tentativas de login ou MFA.
- Senhas demonstrativas devem ser trocadas fora de desenvolvimento.
