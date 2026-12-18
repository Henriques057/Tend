# Tend — Conselho de IA

Quatro mentalidades lendárias debatem a sua próxima grande ideia e devolvem um veredito. O **Tend** é um sistema multi-agente: cada conselheiro simula a forma de pensar de um deles e todos deliberam em conjunto sobre uma proposta.

> Simulação criativa de mentalidades públicas conhecidas — não são as opiniões reais dessas pessoas.

## Os conselheiros

| Conselheiro | Mentalidade | Otimiza por |
| --- | --- | --- |
| Elon Musk | Primeiros princípios e velocidade | Engenharia de raiz, iteração rápida, ousadia técnica |
| Mark Zuckerberg | Rede e conexão social | Efeitos de rede, distribuição, hábitos diários |
| Sam Altman | Produto e amor do utilizador | Experiência do utilizador, timing de mercado, simplicidade |
| Dario Amodei | Segurança e alinhamento | Segurança, longo prazo, riscos sistémicos |

Um moderador neutro fecha a deliberação com os pontos de acordo, as discordâncias e um veredito: **avança, ajusta ou não avança**.

## Como funciona

1. **Avaliação independente** — cada conselheiro emite a sua opinião sobre a proposta, sem ver os outros.
2. **Debate** — rondas em que cada um responde às intervenientes anteriores.
3. **Síntese** — o moderador resume consensos, discordâncias e emite o veredito.

## Uso

Requer Python 3.9+. Sem dependências externas.

```bash
# Modo demo offline: determinístico, não precisa de API keys
python -m tend "Criar uma rede social para partilhar receitas caseiras"

# Com IA real através da API da Mistral
export MISTRAL_API_KEY=sua_chave
python -m tend "Criar uma rede social para partilhar receitas caseiras" --brain mistral --rounds 2
```

- `--brain mock` (default): cérebro determinístico offline, ótimo para demos e testes.
- `--brain mistral`: usa a API de chat da Mistral (`MISTRAL_API_KEY` obrigatória, modelo configurável com `MISTRAL_MODEL`).
- `--rounds N`: número de rondas de debate após a avaliação inicial.

Para instalar o comando `tend`: `pip install .`

## Testes

```bash
python -m unittest discover -s tests -v
```

## Estrutura

```
tend/
  agents.py    # Os quatro conselheiros, as mentalidades e os prompts
  brains.py    # Cérebros: MockBrain (offline) e MistralBrain (API)
  council.py   # Orquestração: avaliação, debate e síntese
  __main__.py  # CLI
tests/
  test_council.py
```
