# A extração: da transcrição ao backlog

Esta é a etapa documentada (não executada neste repo): como a transcrição de uma
reunião vira tarefas priorizadas e rascunhos. É uma única chamada de LLM com um
prompt estruturado, não uma orquestração de agentes.

> No repositório, o resultado desta etapa chega pronto em
> [resumo_matinal.json](../resumo_matinal.json) (fictício). Esta página mostra
> como ele seria gerado de verdade.

## O prompt

A regra de ouro: peça **saída estruturada** (JSON) e dê critérios claros de
prioridade, no vocabulário de requisitos.

```text
Você é um analista de requisitos. Leia a transcrição da reunião e extraia o que
foi decidido, pedido ou deixado em aberto.

Classifique cada item por prioridade:
- P0: bloqueio. Regra de negócio não confirmada, fonte de dado indefinida,
      stakeholder não identificado. Precisa de resposta antes de avançar.
- P1: requisito principal confirmado. KPI mapeado, processo descrito, cálculo
      documentado. Pode virar rascunho de documentação.
- P2: documentação de suporte (dicionário de dados, mapeamento de fontes).
- P3: contexto adicional (benchmark, referência de mercado).

Para cada item, devolva JSON no formato:
{
  "titulo": "curto e objetivo",
  "prioridade": "P0|P1|P2|P3",
  "contexto": "o que foi dito, com a hora da reunião quando possível",
  "acao": "o próximo passo concreto"
}

Responda apenas com a lista JSON. Não invente o que não foi dito.
```

## A chamada (Anthropic SDK)

```python
import os
import json
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def extrair_backlog(transcricao: str) -> list[dict]:
    """Transforma a transcrição de uma reunião em itens de backlog."""
    resposta = client.messages.create(
        model="claude-sonnet-4-6",   # bom custo/qualidade para extração
        max_tokens=2000,
        system=PROMPT_SISTEMA,       # o prompt acima
        messages=[{"role": "user", "content": transcricao}],
    )
    return json.loads(resposta.content[0].text)
```

Sonnet é uma escolha de equilíbrio: extração é tarefa estruturada e de volume, não
precisa do modelo mais caro. Para volumes maiores, Haiku reduz ainda mais o custo.

## Da lista ao resumo matinal

Os itens extraídos de todas as reuniões do dia são consolidados:

- **P0** viram a seção "Precisam de você" (o que trava e exige a sua decisão).
- **P1** viram rascunhos de documentação (cada um num PR) e a seção "Rascunhos
  prontos para revisão".
- O conjunto vira o `resumo_matinal.json` que o
  [overnight_teams.py](../overnight_teams.py) lê para montar o card do Teams.

## Por que confiar nisto

- A saída é **revisável**: tudo vira PR e card, você aprova ou ajusta.
- O prompt proíbe inventar ("não invente o que não foi dito").
- A qualidade depende da transcrição: áudio ruim gera item ruim, e por isso a
  etapa humana de revisão não é opcional, é parte do desenho.
