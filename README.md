# Overnight para reuniões de requisitos

> Enquanto eu durmo, um agente lê as transcrições das minhas reuniões do dia,
> quebra tudo em tarefas, separa o que precisa da minha decisão e prepara os
> rascunhos de documentação. De manhã, o resumo das prioridades já está no Teams.

## O problema

Participo de muitos alinhamentos: refinamento de User Story, daily, levantamento
de requisitos com o cliente. Cada reunião gera decisão, prioridade e ponto em
aberto. E todo Tech Lead conhece o problema: o que foi dito na reunião das 10h
compete pela atenção com o que foi dito na das 16h, e quando você senta para
organizar, metade já escorreu.

A solução óbvia é anotar tudo. Mas anotar no meio da reunião tira você da conversa,
que é justamente onde você precisa estar: ouvindo, questionando, confirmando o que
entendeu.

## A ideia

As reuniões são gravadas e transcritas. À meia-noite, uma rotina lê as
transcrições do dia, usa um LLM para transformar em tarefas priorizadas e
rascunhos de documentação, e me entrega o resumo de manhã no Teams, junto com o
que precisa da minha revisão.

Não é a IA decidindo por mim. **Eu defino o que importa** (quais prioridades o
agente trabalha) e **reviso o resultado**. O que o processo faz é garantir que
nada do que foi dito se perca, e que eu comece o dia sabendo onde focar.

A parte que mais gosto: a entrega chega onde eu já estou. O Teams, que uso o dia
todo, vira o ponto onde o dia já começa organizado.

## O fluxo

```
DURANTE O DIA   reuniões gravadas e transcritas (Fireflies, Krisp, Otter)
                      |
00:00           GitHub Action acorda (cron), sem máquina ligada
                      |
                      +-- LLM: transcrição -> tarefas P0-P3 + rascunhos
                      +-- backlog versionado no repositório (git)
                      +-- abre PR com os rascunhos
                      +-- posta o resumo matinal no Teams (Adaptive Card)
                      |
DE MANHÃ        resumo no Teams + PRs prontos para revisar
```

Detalhe peça por peça em [docs/01-processo-leve.md](docs/01-processo-leve.md).

## O que roda de verdade aqui

Este repositório é a **versão leve** do processo. Para manter honesto:

| Parte | Estado |
|-------|--------|
| Entrega do resumo no Teams ([overnight_teams.py](overnight_teams.py)) | **Roda** |
| Automação que dispara à meia-noite ([overnight.yml](.github/workflows/overnight.yml)) | **Roda** |
| Gravação/transcrição e extração por LLM | Documentado em [docs/](docs/), simulado via [resumo_matinal.json](resumo_matinal.json) |

A versão ambiciosa (com orquestração e geração de código) está registrada, com as
ressalvas honestas, em [docs/03-arquitetura-referencia.md](docs/03-arquitetura-referencia.md).

## Como rodar

### Local

```bash
pip install -r requirements.txt
cp .env.example .env          # preencha TEAMS_WEBHOOK_URL
source .env
python overnight_teams.py     # posta o resumo no canal do Teams
```

O `TEAMS_WEBHOOK_URL` vem de um Incoming Webhook do Teams (via Workflows /
Power Automate, template "Enviar alertas de webhook para um canal"). Recomendado
um canal dedicado, ex: "Overnight".

### Automático (GitHub Actions)

1. Em **Settings > Secrets and variables > Actions**, crie o secret
   `TEAMS_WEBHOOK_URL`.
2. A [Action](.github/workflows/overnight.yml) roda todo dia às 00:00 (BRT) e
   também pelo botão **Run workflow** (`workflow_dispatch`), para disparar na hora.

## Resultado

A mensagem que chega no Teams de manhã:

<!-- Substitua pelo seu print -->
![Resumo matinal no Teams](docs/print-teams.png)

> Dica de print honesto: fotografe o card no Teams e também o run da GitHub Action
> (com carimbo de hora e o check verde). Um mostra a entrega, o outro mostra que
> foi automático.

## Estrutura

```
overnight-teams/
├── overnight_teams.py            # entrega: monta e posta o card no Teams
├── resumo_matinal.json           # backlog fictício (saída simulada da extração)
├── .github/workflows/overnight.yml
├── docs/
│   ├── 01-processo-leve.md
│   ├── 02-extracao-llm.md
│   └── 03-arquitetura-referencia.md
├── requirements.txt
└── .env.example
```

## Nota

Todos os dados deste repositório são fictícios e servem para demonstração.
