# Escopo do campus

Aplicação web do projeto da Aula 7: estudantes publicam relatos de aula e consultam a rotina de outros cursos.

## Requisitos

- Python 3.12
- Flask e Flask-SQLAlchemy
- SQLite
- pytest

## Estrutura

- `app.py`: fábrica da aplicação, rotas web e inicialização do banco.
- `api.py`: API REST versionada em `/api/v1/relatos`.
- `models.py`: entidade `Relato` e persistência com SQLAlchemy.
- `servicos.py`: validações e regras de negócio independentes do Flask.
- `forms.py`: contrato dos campos da interface.
- `index.html`: interface web responsiva.
- `tests/`: testes de regras, rotas e API.
- `docs/adr/`: decisões arquiteturais.

## Instalar e executar

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Acesse `http://127.0.0.1:5000`. O banco SQLite `escopo_do_campus.db` é criado automaticamente na raiz do projeto.

Para carregar dados demonstrativos:

```bash
python seed.py
```

## API REST

| Método | Rota | Resposta |
|---|---|---|
| `GET` | `/api/v1/relatos` | Lista relatos; aceita filtros `curso`, `semestre`, `estado` e `busca` |
| `GET` | `/api/v1/relatos/<id>` | Detalha um relato ou retorna `404` |
| `POST` | `/api/v1/relatos` | Cria um relato; retorna `201` ou `400` |
| `GET` | `/health` | Retorna o estado da aplicação |

Exemplo:

```bash
curl -X POST http://127.0.0.1:5000/api/v1/relatos \
  -H "Content-Type: application/json" \
  -d '{"course":"Engenharia","subject":"Banco de Dados","semester":"2026/2","state":"Interessante","text":"A aula apresentou exemplos práticos que ajudaram a entender persistência."}'
```

## Regras implementadas

- Curso, matéria, semestre, estado e texto são obrigatórios.
- O texto deve ter entre 30 e 600 caracteres e não pode conter HTML.
- O estado deve pertencer à lista `Interessante`, `Dia de avaliação`, `Tediosa` ou `Normal`.
- São permitidas de 1 a 3 áreas de interesse, sem duplicações.
- Os dados são persistidos no SQLite e reaparecem após reiniciar a aplicação.

## Testar

```bash
python -m pytest tests -v
python -m pytest --cov=. --cov-report=term-missing
```

O workflow em `.github/workflows/testes.yml` executa a suíte em cada push e pull request.

## Versionamento

Esta é a versão `0.1` inicial. Commits futuros devem seguir o padrão:

- `feat:` nova funcionalidade
- `fix:` correção
- `refactor:` melhoria interna
- `test:` testes
- `docs:` documentação

```bash
git status
git add .
git commit -m "feat: versão inicial do Escopo do campus"
git branch -M main
git push -u origin main
git tag -a v0.1 -m "Versão 0.1"
git push origin v0.1
```