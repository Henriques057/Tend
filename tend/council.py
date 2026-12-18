from dataclasses import dataclass

from .agents import AGENTS, MODERATOR
from .brains import Brain, ChatMessage


@dataclass
class Speech:
    agent_key: str
    agent_name: str
    round: int
    content: str


@dataclass
class CouncilResult:
    proposal: str
    speeches: list[Speech]
    synthesis: str


class Council:
    def __init__(self, brain: Brain, rounds: int = 1):
        if rounds < 0:
            raise ValueError("O número de rondas não pode ser negativo.")
        self.brain = brain
        self.rounds = rounds

    def convene(self, proposal: str) -> CouncilResult:
        proposal = proposal.strip()
        if not proposal:
            raise ValueError("A proposta não pode estar vazia.")

        transcript = [ChatMessage(role="user", content=proposal)]
        speeches: list[Speech] = []

        def run_round(round_number: int) -> None:
            if round_number > 0:
                transcript.append(
                    ChatMessage(
                        role="user",
                        content=(
                            f"Ronda de debate #{round_number}: reagem às "
                            "intervenientes dos outros conselheiros, citando "
                            "pontos concretos de acordo ou discordância."
                        ),
                    )
                )
            for agent in AGENTS:
                reply = self.brain.complete(agent, list(transcript))
                transcript.append(
                    ChatMessage(
                        role="assistant", content=reply, sender=agent.name
                    )
                )
                speeches.append(
                    Speech(agent.key, agent.name, round_number, reply)
                )

        run_round(0)
        for round_number in range(1, self.rounds + 1):
            run_round(round_number)

        synthesis = self.brain.complete(MODERATOR, list(transcript))
        return CouncilResult(proposal, speeches, synthesis)
