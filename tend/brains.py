import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Protocol

from .agents import AGENTS, Agent


@dataclass
class ChatMessage:
    role: str
    content: str
    sender: str = ""


class Brain(Protocol):
    def complete(self, agent: Agent, messages: list[ChatMessage]) -> str:
        ...


_ASSESSMENTS = {
    "musk": (
        "Primeiros princípios sobre «{proposal}»: decompo o problema até à "
        "lógica e à física. A versão mais simples disto construo-se em dias, "
        "não em anos. Avanço já com um protótipo."
    ),
    "zuckerberg": (
        "Sobre «{proposal}»: pergunto primeiro se cria hábitos e efeitos de "
        "rede. Se as pessoas partilharem isto com os amigos, o crescimento "
        "cuida de si próprio."
    ),
    "altman": (
        "Sobre «{proposal}»: testo a experiência do utilizador em dois "
        "minutos. Se não houver um momento 'uau' imediato, nada mais importa."
    ),
    "amodei": (
        "Sobre «{proposal}»: avalio primeiro os riscos de longo prazo. Quais "
        "são as safeguards, os modos de falha e o impacto sistémico antes "
        "de escalarmos?"
    ),
}

_REBUTTALS = {
    "musk": (
        "Recordo o primeiro princípio: simplifiquem. Muitas objecções de "
        "processo são risco disfarçado de cautela. Protótipo agora e "
        "aprende com os utilizadores."
    ),
    "zuckerberg": (
        "A questão não é técnica, é de distribuição. Sem um ciclo social "
        "integrado, até a melhor funcionalidade do mundo fica esquecida."
    ),
    "altman": (
        "O utilizador não lê roadmaps, sente produtos. Simplifiquem a "
        "experiência antes de adicionar qualquer funcionalidade."
    ),
    "amodei": (
        "Antes de avançarmos, preciso de safeguards claras e de um plano de "
        "contingência para os modos de falha identificados."
    ),
}


class MockBrain:
    """Cérebro determinístico offline para demos e testes."""

    def complete(self, agent: Agent, messages: list[ChatMessage]) -> str:
        if agent.key == "moderator":
            return self._synthesize(messages)
        proposal = next(
            (m.content for m in messages if m.role == "user"), ""
        )
        last_user = next(
            (m.content for m in reversed(messages) if m.role == "user"),
            proposal,
        )
        template = (_REBUTTALS if last_user != proposal else _ASSESSMENTS)[
            agent.key
        ]
        return template.format(proposal=proposal)

    def _synthesize(self, messages: list[ChatMessage]) -> str:
        lines = ["**Síntese do Conselho**"]
        for member in AGENTS:
            speeches = [
                m for m in messages
                if m.role == "assistant" and m.sender == member.name
            ]
            if speeches:
                summary = speeches[-1].content.splitlines()[0]
                lines.append(
                    f"- {member.name} ({member.mentality}): {summary}"
                )
        lines.append("")
        lines.append(
            "Veredito (modo demo): defina MISTRAL_API_KEY e use "
            "--brain mistral para uma síntese generada por IA real."
        )
        return "\n".join(lines)


class MistralBrain:
    """Cérebro que usa a API de chat da Mistral."""

    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.environ.get("MISTRAL_API_KEY")
        self.model = model or os.environ.get(
            "MISTRAL_MODEL", "mistral-small-latest"
        )
        if not self.api_key:
            raise ValueError(
                "Defina MISTRAL_API_KEY para usar o cérebro Mistral."
            )

    def complete(self, agent: Agent, messages: list[ChatMessage]) -> str:
        payload = [
            {"role": "system", "content": agent.prompt},
            *(
                {
                    "role": m.role,
                    "content": (
                        f"{m.sender}: {m.content}" if m.sender else m.content
                    ),
                }
                for m in messages
            ),
        ]
        request = urllib.request.Request(
            "https://api.mistral.ai/v1/chat/completions",
            data=json.dumps(
                {"model": self.model, "messages": payload}
            ).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
