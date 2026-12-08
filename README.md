# Escopo do campus

Aplicação web para estudantes compartilharem relatos acadêmicos, perguntas e imagens, além de comentarem experiências sobre cursos e matérias.

## Versão atual: v2.1.0

A v2.1 mantém autenticação e perfis, adiciona vínculo de curso pesquisável à conta e permite informar a faculdade opcionalmente em cada relato. Também mantém comentários, perguntas e upload opcional de imagem.

## Requisitos

- Python 3.12 ou superior
- Flask, Flask-SQLAlchemy e Flask-Login
- Flask-WTF para CSRF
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

Contas demonstrativas:

| Usuário | Senha | Perfil |
|---|---|---|
| `estudante` | `Estudante@123` | estudante |
| `moderador` | `Moderador@123` | moderador |

Troque ou remova as contas demonstrativas fora de desenvolvimento.

## Recursos da v2.0

- Publicação de relato com curso, matéria, semestre, área e estado.
- Opção “Outro” e campo textual personalizado.
- Pergunta opcional com filtro exclusivo.
- Uma imagem JPG, PNG ou WebP de até 3 MB.
- Comentários em relatos.
- Login, logout e perfis.
- Cadastro de conta com curso selecionado de um catálogo pesquisável; opção “Outro” sem campo livre.
- Troca de curso pelo painel da conta.
- Faculdade opcional em cada relato.
- Edição e exclusão pelo autor ou moderador.
- Formulário de publicação em página própria (`/publicar`).
- Comentários recolhidos até a pessoa selecionar “Comentar”.
- Log de auditoria de ações relevantes.

## API

| Método | Rota |
|---|---|
| `GET` | `/api/v1/relatos` |
| `GET` | `/api/v1/relatos?tipo=pergunta` |
| `GET` | `/api/v1/relatos/<id>` |
| `POST` | `/api/v1/relatos` |
| `PUT` | `/api/v1/relatos/<id>` |
| `DELETE` | `/api/v1/relatos/<id>` |
| `GET` | `/api/v1/relatos/<id>/comentarios` |
| `POST` | `/api/v1/relatos/<id>/comentarios` |
| `GET` | `/api/v1/uploads/<nome>` |
| `POST` | `/login` |
| `POST` | `/cadastro` |
| `POST` | `/logout` |
| `GET` | `/api/v1/sessao` |
| `GET` | `/api/v1/cursos?busca=<termo>` |
| `POST` | `/api/v1/conta/curso` |

## Segurança

- Hash scrypt das senhas.
- Bloqueio temporário após tentativas excessivas de login.
- CSRF em ações que alteram estado.
- Autorização por autor ou moderador.
- Validação de HTML em relatos e comentários.
- Validação de tamanho, extensão, MIME e assinatura das imagens.
- Nome aleatório para impedir colisão ou previsão de arquivo.
- CSP, X-Frame-Options, no-sniff, Referrer-Policy e Permissions-Policy.
- Audit log com evento, ator, IP e horário.

## Testes

```bash
python -m pytest tests -v
python -m pytest --cov=. --cov-report=term-missing
```

## Documentação

- `docs/BOOK_Ciclo2.md`
- `docs/SEGURANCA_OWASP.md`
- `docs/release-v2.0.md`
- `docs/release-v2.0.5.md`
- `templates/falas.txt`
- `templates/seguranca.txt`
- `templates/rodar.txt`
- `docs/LOG_MUDANCAS.md`
- `docs/adr/ADR-003-comentarios-perguntas-imagens.md`