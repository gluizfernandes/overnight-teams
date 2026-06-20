# Arquitetura de referência (a versão ambiciosa)

Este documento registra a visão completa do Processo Overnight, mais ambiciosa do
que a [versão leve](01-processo-leve.md) que este repositório implementa. Está
aqui como referência de para onde o processo pode evoluir, com honestidade sobre
o que já é confiável e o que ainda é experimental.

## O fluxo ampliado

```
Reunião gravada -> transcrição
      |
      v
Receptor de webhook  ->  roteia por tags para o repositório certo
      |
      v
Agente de reunião quebra a transcrição em tarefas P0-P3
      |
      v
[meia-noite] Orquestrador acorda
      |
      v
Aciona sub-agentes especializados por tarefa
      |
      v
Você acorda com PRs para revisar + resumo no Teams
```

## Componentes

| Componente | Papel |
|------------|-------|
| Ferramenta de gravação | Captura e transcreve |
| Receptor de webhook | Recebe a transcrição e roteia por tags |
| Agente de reunião | Quebra a transcrição em tarefas priorizadas |
| Backlog store | Guarda as tarefas |
| Orquestrador | Coordena o trabalho da madrugada |
| Sub-agentes especializados | Executam cada tarefa |
| GitHub / GitLab | Destino dos PRs |

## O que é honesto dizer sobre esta versão

**Confiável hoje:** a parte que gera **documentação** (rascunho de requisitos,
mapa de KPIs, perguntas em aberto). É revisável e de baixo risco.

**Ainda experimental:** sub-agentes que **escrevem código e abrem PR sozinhos**
durante a madrugada. Mesmo as ferramentas dedicadas a isso erram com frequência;
rodar sem supervisão entrega PRs que parecem certos e não são. Para código, trate
como protótipo, não como produção.

**Cuidado de vocabulário:** chamar um receptor de webhook de "MCP" é impreciso.
MCP (Model Context Protocol) é um protocolo de interação entre LLM e ferramentas,
não um roteador de eventos. Para um receptor de webhook, descreva pelo que ele é:
um endpoint que recebe a transcrição e dispara o processamento.

## Quando vale subir esta versão

- Quando o volume de reuniões e projetos justifica orquestração e observabilidade.
- Quando o backlog precisa de governança e convém viver numa plataforma de dados
  (ex: tabelas governadas, com uma camada de consulta em linguagem natural por
  cima).
- Quando há um time para revisar e manter os agentes.

Para uma pessoa automatizando a própria rotina, comece pela
[versão leve](01-processo-leve.md). Ela entrega a mesma promessa com um décimo das
peças.
