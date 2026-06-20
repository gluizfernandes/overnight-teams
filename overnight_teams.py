#!/usr/bin/env python3
"""Processo Overnight (versão leve) -- entrega do resumo matinal no Teams.

Lê o backlog do dia (resumo_matinal.json), monta um Adaptive Card de briefing e
posta no canal do Teams via Incoming Webhook (Workflows / Power Automate).

Esta é a única parte que roda de verdade. A extração transcrição -> backlog é
documentada em docs/02-extracao-llm.md; aqui o backlog já vem pronto (fictício,
marcado como simulação).

Config por variável de ambiente (nunca hardcoded):
    TEAMS_WEBHOOK_URL   URL do Incoming Webhook do canal do Teams.

Uso:
    export TEAMS_WEBHOOK_URL="https://..."
    python overnight_teams.py                 # usa resumo_matinal.json ao lado do script
    python overnight_teams.py outro.json      # usa outro backlog
"""

from __future__ import annotations

import os
import sys
import json
import logging
from pathlib import Path
from typing import Any

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("overnight")

HTTP_TIMEOUT_S = 30


class EntregaError(RuntimeError):
    """Falha ao montar ou postar o resumo no Teams."""


def carregar_backlog(caminho: Path) -> dict[str, Any]:
    """Lê o backlog do dia a partir de um arquivo JSON."""
    if not caminho.exists():
        raise EntregaError(f"Backlog não encontrado: {caminho}")
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise EntregaError(f"Backlog inválido ({caminho}): {exc}") from exc


def _bloco_texto(texto: str, **kwargs: Any) -> dict[str, Any]:
    return {"type": "TextBlock", "text": texto, "wrap": True, **kwargs}


def montar_card(backlog: dict[str, Any]) -> dict[str, Any]:
    """Monta o envelope do Adaptive Card matinal que o Teams espera.

    Formato do Incoming Webhook (Workflows): {"type":"message","attachments":
    [{contentType, content: <AdaptiveCard>}]}.
    """
    data = backlog.get("data", "")
    body: list[dict[str, Any]] = [
        _bloco_texto(f"Resumo Overnight · {data}", size="Small", isSubtle=True),
        _bloco_texto("Bom dia. Enquanto você dormia, processei as reuniões de ontem.",
                     weight="Bolder", size="Medium", spacing="None"),
    ]

    # Reuniões processadas
    reunioes = backlog.get("reunioes_processadas", [])
    if reunioes:
        body.append(_bloco_texto("Reuniões processadas", weight="Bolder",
                                 separator=True, spacing="Medium"))
        for r in reunioes:
            linha = f"• {r.get('titulo','')} ({r.get('hora','')})"
            if r.get("projeto"):
                linha += f" · {r['projeto']}"
            body.append(_bloco_texto(linha, spacing="None"))

    # P0 em aberto (precisam de você)
    p0 = backlog.get("p0_aberto", [])
    if p0:
        body.append(_bloco_texto("Precisam de você (em aberto)", weight="Bolder",
                                 color="Attention", separator=True, spacing="Medium"))
        for item in p0:
            body.append({
                "type": "Container",
                "spacing": "Small",
                "items": [
                    _bloco_texto(item.get("titulo", ""), weight="Bolder"),
                    _bloco_texto(item.get("contexto", ""), isSubtle=True, spacing="None"),
                    _bloco_texto(f"Ação: {item.get('acao','')}", spacing="None"),
                ],
            })

    # P1 rascunhos prontos para revisão
    p1 = backlog.get("p1_rascunhos", [])
    if p1:
        body.append(_bloco_texto("Rascunhos prontos para revisão", weight="Bolder",
                                 color="Good", separator=True, spacing="Medium"))
        for item in p1:
            ref = " · ".join(p for p in (item.get("reuniao", ""),
                                         f"PR {item['pr']}" if item.get("pr") else "") if p)
            body.append(_bloco_texto(f"• {item.get('titulo','')}  ({ref})", spacing="None"))

    # Rodapé
    body.append(_bloco_texto(
        "Você define o que importa e revisa. A execução fica com o agente.",
        isSubtle=True, separator=True, spacing="Medium", size="Small"))
    body.append(_bloco_texto(
        "Simulação com dados fictícios.", isSubtle=True, size="Small", spacing="None"))

    card = {
        "type": "AdaptiveCard",
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "version": "1.4",
        "body": body,
    }
    return {
        "type": "message",
        "attachments": [{
            "contentType": "application/vnd.microsoft.card.adaptive",
            "content": card,
        }],
    }


def postar_teams(payload: dict[str, Any], webhook_url: str) -> None:
    """Posta o Adaptive Card no canal do Teams via Incoming Webhook."""
    try:
        r = requests.post(webhook_url, json=payload, timeout=HTTP_TIMEOUT_S)
    except requests.RequestException as exc:
        raise EntregaError(f"Falha ao postar no Teams: {exc}") from exc
    if not r.ok:
        raise EntregaError(f"Webhook do Teams retornou HTTP {r.status_code}: {r.text[:300]}")
    log.info("Resumo matinal postado no Teams com sucesso.")


def main(argv: list[str]) -> int:
    webhook = os.environ.get("TEAMS_WEBHOOK_URL")
    if not webhook:
        log.error("TEAMS_WEBHOOK_URL não definido. Configure a variável de ambiente "
                  "(ou o GitHub Secret) antes de rodar.")
        return 2

    caminho = Path(argv[1]) if len(argv) > 1 else Path(__file__).parent / "resumo_matinal.json"
    try:
        backlog = carregar_backlog(caminho)
        log.info("Backlog carregado: %s", caminho.name)
        payload = montar_card(backlog)
        postar_teams(payload, webhook)
    except EntregaError as exc:
        log.error("Erro na entrega: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
