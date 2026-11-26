# Release v2.0.5

## Interface
- Removido o seletor e o código de idiomas PT/EN/ES.
- Formulário de publicação movido da página inicial para `/publicar`.
- Cabeçalho e atalhos de escrita levam à nova página.
- Checkbox renomeado para “Marcar esta publicação como pergunta”.
- Comentários ficam recolhidos; clicar em “Comentar” revela o campo.
- Após abrir, o foco vai para a caixa de comentário; o botão vira “Cancelar”.
- Eventos de comentário delegados ao mural para continuar funcionando após filtros e re-renderização.

## Validação
- 25 testes automatizados aprovados.
- Verificação visual das rotas `/` e `/publicar`.
- Verificado que o campo de comentário abre ao clicar e recebe foco.
