# O processo leve, peça por peça

Esta é a versão enxuta do Processo Overnight: a que uma pessoa consegue subir e
manter sozinha, sem servidor, sem banco e sem orquestração frágil. Ela gera
**documentação** de requisitos, não código, que é o que dá para confiar sem
supervisão.

## O fluxo

```
DURANTE O DIA
  reuniões gravadas e transcritas automaticamente (Fireflies, Krisp, Otter)
        |
        v
00:00   GitHub Action acorda (cron). Sem máquina ligada: o GitHub roda e desliga.
        |
        +-- 1. Junta as transcrições do dia (via API da ferramenta de reunião)
        +-- 2. Manda ao LLM com um prompt estruturado:
        |        "extraia tarefas, classifique P0-P3, rascunhe as seções de
        |         requisitos, liste as perguntas P0 em aberto"
        +-- 3. Recebe JSON de tarefas + rascunhos em markdown
        +-- 4. Grava no próprio repo: backlog/ e docs/requisitos/
        +-- 5. Abre um PR com os rascunhos
        +-- 6. Posta o resumo matinal no Teams (Adaptive Card)
        |
        v
DE MANHÃ
  você vê o resumo no Teams (prioridades + o que precisa de você),
  abre os PRs, aprova ou ajusta
```

## As peças

| Peça | O que é | Por que assim |
|------|---------|---------------|
| Gravação | Fireflies, Krisp ou Otter | Transcrevem sozinhos; têm API para puxar depois |
| Agendador | GitHub Action agendada (`cron`) | Roda na nuvem do GitHub, nada para manter no ar |
| Extração | Uma chamada de LLM com prompt estruturado | A inteligência mora aqui, e é só isto |
| Backlog | Arquivos no próprio repositório (git) | Histórico, diff, auditável, sem banco |
| Entrega | PR no GitHub + card no Teams | Você revisa onde já trabalha |
| Humano | Define prioridades e revisa | A IA rascunha, não decide |

## Por que é confiável

A diferença central para a versão ambiciosa (ver
[03-arquitetura-referencia.md](03-arquitetura-referencia.md)) é o que o sistema
produz: **rascunho de documentação**, não código de produção. Se a extração
errar, você corrige no PR em segundos. Escrever código e abrir PR sozinho durante
a madrugada é justamente a parte que ainda não é confiável sem supervisão, e por
isso fica de fora aqui.

## Custo e operação

- Sem servidor: a GitHub Action é efêmera.
- Sem banco: o backlog vive no git.
- Sem orquestração: uma chamada de LLM resolve a extração.
- Custo praticamente nulo: transcrição em plano gratuito, GitHub Actions no free
  tier, API do LLM em centavos por dia para poucas reuniões, webhook do Teams
  gratuito.

## O que roda neste repositório

Deste fluxo, o que está implementado e roda de verdade é a **entrega no Teams**
([overnight_teams.py](../overnight_teams.py)) e a **automação que a dispara**
([overnight.yml](../.github/workflows/overnight.yml)). A extração transcrição ->
backlog está descrita em [02-extracao-llm.md](02-extracao-llm.md); aqui o backlog
chega pronto em [resumo_matinal.json](../resumo_matinal.json), com dados fictícios.
