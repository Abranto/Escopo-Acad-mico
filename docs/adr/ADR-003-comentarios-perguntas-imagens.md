# ADR-003 — Comentários, perguntas e imagens na v2.0

- **Status:** Aceita
- **Data:** 24/11/2026

## Contexto
Relatos precisavam permitir complementação comunitária, dúvidas explícitas e evidências visuais sem transformar a interface em um sistema complexo.

## Decisão
Criar comentários como entidade vinculada ao relato, campo opcional de pergunta no próprio relato e upload único de imagem armazenado fora do banco. Usar filtro server-side para perguntas e interface existente para os demais filtros.

## Alternativas consideradas
- Comentários JSON embutidos no relato: descartado por dificultar autorização, ordenação e auditoria.
- Armazenar imagem em BLOB: descartado por aumentar o banco e dificultar reprodução.
- Markdown ou HTML: descartado por ampliar superfície XSS.

## Consequências
Ganha-se colaboração e evidência visual com controle de tamanho e tipo. A arquitetura passa a exigir limpeza de arquivos órfãos e armazenamento de produção compartilhado em versões futuras.
