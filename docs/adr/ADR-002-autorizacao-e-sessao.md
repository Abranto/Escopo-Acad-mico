# ADR-002 — Sessão e autorização de relatos

- **Status:** Aceita
- **Data:** 24/11/2026

## Contexto
A v1.0 permitia criar relatos sem identificação persistente do autor. A v1.1 precisa permitir edição e exclusão apenas pelo proprietário ou por moderador.

## Decisão
Usar Flask-Login para sessão, Werkzeug para hash de senha e Flask-WTF para CSRF. A autorização verifica o perfil do usuário ou o vínculo `relato.autor_id == usuario.id`.

## Alternativa considerada
Autenticação baseada apenas em sessão manual foi descartada porque repetiria lógica de cookies, carregamento de usuário e autorização.

## Consequências
O sistema ganha perfis e segurança, mas exige gerenciamento de segredo por ambiente e migração do banco existente.
