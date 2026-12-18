import argparse
import sys

from . import __version__
from .brains import MockBrain, MistralBrain
from .council import Council


def build_brain(name: str):
    if name == "mock":
        return MockBrain()
    if name == "mistral":
        return MistralBrain()
    raise ValueError(f"Cérebro desconhecido: {name}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="tend",
        description=(
            "Conselho de IA: quatro mentalidades debatem a sua proposta "
            "e devolvem um veredito."
        ),
    )
    parser.add_argument(
        "proposal",
        help="A proposta ou decisão que o conselho vai deliberar.",
    )
    parser.add_argument(
        "--brain",
        choices=["mock", "mistral"],
        default="mock",
        help="mock: demo offline determinística (default); mistral: IA real.",
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=1,
        help="Número de rondas de debate após a avaliação (default: 1).",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)

    try:
        council = Council(build_brain(args.brain), rounds=args.rounds)
        result = council.convene(args.proposal)
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2

    for speech in result.speeches:
        label = (
            "avaliação" if speech.round == 0 else f"debate #{speech.round}"
        )
        print(f"[{label}] {speech.agent_name}: {speech.content}\n")
    print(result.synthesis)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
