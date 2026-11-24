# Release v2.0 — Comunidade e Segurança

## Novidades
- Comentários vinculados a cada relato.
- Campo opcional de pergunta no relato.
- Filtro exclusivo de perguntas.
- Um anexo de imagem por relato: JPG, PNG ou WebP.
- Opção “Outro” em curso, matéria, semestre, professor, área e estado.
- Seletor visual de idiomas PT, EN e ES.
- Entidades `Comentario` e `AuditLog`.
- Limite de tamanho de 3 MB por upload.
- Verificação de extensão, MIME e assinatura binária da imagem.
- Hash scrypt de senha.
- Limite de tentativas de login por endereço IP.
- Migração automática das novas colunas SQLite.

## API adicionada
- `GET /api/v1/relatos?tipo=pergunta`
- `GET /api/v1/relatos/<id>/comentarios`
- `POST /api/v1/relatos/<id>/comentarios`
- `GET /api/v1/uploads/<nome>`

## Segurança
- CSRF mantido em operações que alteram estado.
- Nenhum arquivo mantém o nome original enviado.
- Nome aleatório impede sobrescrição e previsão de caminho.
- Extensão, MIME e assinatura precisam coincidir.
- HTML continua bloqueado em relatos e comentários.
- Atualização e exclusão continuam limitadas ao autor ou moderador.
- Logs registram evento, ator, IP e horário.

## Qualidade
- 23 testes automatizados.
- Cobertura de perguntas, comentários, campos personalizados e upload inválido.
- GitHub Actions em push e pull request.

## Próxima melhoria
- Interação real com participantes documentada na Ficha 18.
- Docker/Compose para reprodução externa completa.
