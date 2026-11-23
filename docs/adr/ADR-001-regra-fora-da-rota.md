# ADR-001 — Validação de relatos isolada em `servicos.py`

- **Status:** Aceita
- **Data:** 28/09/2026

## Contexto

O relato precisa respeitar campos obrigatórios, estados fechados, limite de texto e ausência de HTML. A mesma regra deve ser usada pela tela e pela API.

## Decisão

Manter a validação em funções puras de `servicos.py`. `api.py` recebe a requisição, chama o serviço e persiste o modelo apenas quando a entrada é válida.

## Alternativa considerada

Validar diretamente dentro da rota. Foi descartado porque duplicaria regra entre a interface web e futuros clientes da API e dificultaria os testes.

## Consequências

Os testes de regra não precisam subir Flask nem banco. Em contrapartida, existe uma camada adicional para um fluxo pequeno.