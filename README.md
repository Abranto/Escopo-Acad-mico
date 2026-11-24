# Escopo do campus

Aplicação web para estudantes publicarem relatos sobre aulas e consultarem experiências por curso, matéria, semestre, estado e área de interesse.

## Versão atual: v1.1

A v1.1 mantém o MVP da v1.0 e adiciona sessão, perfis, edição, exclusão e controles básicos de segurança.

## Requisitos

- Python 3.12 ou superior
- Flask e Flask-SQLAlchemy
- Flask-Login e Flask-WTF
- SQLite
- pytest

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SECRET_KEY='uma-chave-secreta-longa-e-unica'
python app.py
```

Acesse `http://127.0.0.1:5000`.

O banco SQLite é criado automaticamente. Para recriar os dados demonstrativos:

```bash
python seed.py
```

Contas de demonstração:

| Usuário | Senha | Perfil |
|---|---|---|
| `estudante` | `Estudante@123` | cria e altera seus relatos |
| `moderador` | `Moderador@123` | pode moderar relatos |

> Troque ou remova as contas demonstrativas antes de produção.

## Arquitetura

- `app.py`: fábrica, sessão, segurança HTTP e inicialização.
- `api.py`: API REST versionada em `/api/v1`.
- `models.py`: usuários e relatos com SQLAlchemy.
- `servicos.py`: validação independente do Flask.
- `index.html`: interface responsiva e integração por `fetch`.
- `tests/`: regras, rotas, API e autorização.
- `docs/`: Book, OWASP e decisões arquiteturais.

## API

| Método | Rota | Resposta |
|---|---|---|
| `GET` | `/api/v1/relatos` | Lista relatos e aceita filtros |
| `GET` | `/api/v1/relatos/<id>` | Detalha um relato |
| `POST` | `/api/v1/relatos` | Cria um relato |
| `PUT` | `/api/v1/relatos/<id>` | Atualiza pelo autor ou moderador |
| `DELETE` | `/api/v1/relatos/<id>` | Exclui pelo autor ou moderador |
| `POST` | `/login` | Inicia sessão |
| `POST` | `/logout` | Encera sessão |
| `GET` | `/api/v1/sessao` | Consulta usuário e token CSRF |

Todas as operações de alteração exigem sessão CSRF válida.

## Segurança

- Senhas armazenadas com hash Werkzeug.
- Fluxos de login com Flask-Login.
- Proteção CSRF em produção.
- Separação de acesso por autor e moderador.
- Bloqueio de HTML no relato.
- Escape de dados exibidos pelo JavaScript.
- Cabeçalhos X-Content-Type-Options, X-Frame-Options, CSP e Permissions-Policy.
- Modo debug desativado no ponto de entrada.

## Testes

```bash
python -m pytest tests -v
python -m pytest --cov=. --cov-report=term-missing
```

A suíte cobre regras, rotas, API, autenticação e autorização.

## Reproduzir

1. Clone o repositório.
2. Entre na versão desejada.
3. Crie e ative o ambiente virtual.
4. Instale `requirements.txt`.
5. Defina `SECRET_KEY`.
6. Execute `python app.py`.
7. Execute `python -m pytest tests -v`.

Detalhes estão em `docs/BOOK_Ciclo2.md`, `docs/SEGURANCA_OWASP.md` e `docs/release-v1.1.md`.