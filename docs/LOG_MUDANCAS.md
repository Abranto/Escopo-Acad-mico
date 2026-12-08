# Log de mudanças — v2.0

## 08/12/2026 — v2.1.0

### Contas e cursos
- Adicionada tabela local pesquisável de cursos, incluindo a opção “Outro”.
- Cadastro de estudante agora exige a seleção de um curso do catálogo.
- Adicionada troca de curso pelo painel da conta.
- Adicionado painel de conta no cabeçalho com identificação por iniciais e opção de sair.

### Relatos e identidade
- Removidas referências visíveis a CEUB para tornar a interface institucionalmente neutra.
- Adicionado campo opcional de faculdade aos relatos, com persistência e exibição no mural.
- Publicação exige autenticação também no endpoint da API.

### Documentação e validação
- Criado roteiro de falas para o pitch e resumo dos controles de segurança.
- Adicionada migração automática para os novos campos do banco SQLite.
- Testes cobrem cadastro, curso, publicação autenticada, faculdade e persistência.

## 24/11/2026

### Comunicação
- Adicionado comentário em relatos.
- Adicionado campo opcional de pergunta.
- Adicionado filtro `tipo=pergunta`.
- Adicionada seção de comentários no cartão da interface.

### Campos personalizados
- Adicionada opção Outro para estado.
- Adicionado campo de texto personalizado para áreas separadas por vírgula.

### Multilíngue
- Adicionados seletores PT, EN e ES na interface.
- Atributo `lang` atualizado conforme idioma selecionado.

### Correção de idioma
- O seletor PT/EN/ES agora traduz navegação, títulos, busca, filtros e formulário.
- O idioma escolhido é salvo no navegador e restaurado ao recarregar.

### Upload seguro
- Permitidos JPG, PNG e WebP.
- Limite máximo estabelecido em 3 MB.
- Nome de arquivo substituído por token aleatório.
- Validação por extensão, MIME e assinatura de arquivo.
- Upload servido por rota dedicada.

### Segurança
- Senhas convertidas para hash scrypt.
- Adicionado bloqueio temporário após cinco falhas de login por IP.
- Expandido log de auditoria com evento, autor, IP e data.
- Mantidos CSRF, cookies HttpOnly/SameSite, CSP e cabeçalhos de segurança.
- Mantida autorização por autor ou moderador.

### Persistência
- Criadas tabelas e relacionamentos para Comentario e AuditLog.
- Adicionadas colunas pergunta e imagem ao relato.
- Adicionada migração automática para SQLite existente.

### Qualidade
- Criados testes de perguntas, comentários e upload inválido.
- Suíte expandida de 18 para 23 testes.

### Perguntas como classificação
- Removido o campo textual de pergunta.
- Adicionada a caixa “Esta publicação é uma pergunta?”.
- Perguntas usam a flag booleana `pergunta` no banco e `isQuestion` na API.
- O filtro de tipo mostra somente publicações marcadas como pergunta.

### Simplificação do formulário
- Removidas caixas de outro curso, outra matéria e outro semestre.
- Removido o campo professor da publicação e da interface.
- Removida a caixa personalizada de outra área separada por vírgulas.
- Mínimo do relato reduzido de 30 para 1 caractere.

## 26/11/2026 — v2.0.5

### Interface e fluxo de publicação
- Removido o seletor e o código de idiomas PT/EN/ES.
- Movido o formulário de publicação da home para a página `/publicar`.
- Adicionado link de publicação no cabeçalho da home.
- Alterado o rótulo para “Marcar esta publicação como pergunta”.
- Comentários agora mostram apenas o botão “Comentar”; o campo abre sob demanda.
- Corrigidos handlers de comentário para funcionar após re-renderização dos cards.
