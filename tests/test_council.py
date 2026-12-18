import os
import unittest

from tend.agents import AGENTS, MODERATOR
from tend.brains import MistralBrain, MockBrain
from tend.council import Council

PROPOSAL = "Criar uma rede social para partilhar receitas caseiras."


class CouncilTest(unittest.TestCase):
    def test_convene_covers_all_agents_and_synthesis(self):
        result = Council(MockBrain(), rounds=1).convene(PROPOSAL)

        self.assertEqual(result.proposal, PROPOSAL)
        expected_keys = {agent.key for agent in AGENTS}
        round_zero = [s for s in result.speeches if s.round == 0]
        debate = [s for s in result.speeches if s.round == 1]
        self.assertEqual({s.agent_key for s in round_zero}, expected_keys)
        self.assertEqual({s.agent_key for s in debate}, expected_keys)
        self.assertTrue(result.synthesis)
        for agent in AGENTS:
            self.assertIn(agent.name, result.synthesis)

    def test_rounds_control_debate_length(self):
        result = Council(MockBrain(), rounds=3).convene(PROPOSAL)
        self.assertEqual(len(result.speeches), len(AGENTS) * 4)

    def test_deterministic_in_mock_mode(self):
        first = Council(MockBrain(), rounds=2).convene(PROPOSAL)
        second = Council(MockBrain(), rounds=2).convene(PROPOSAL)
        self.assertEqual(first, second)

    def test_empty_proposal_rejected(self):
        with self.assertRaises(ValueError):
            Council(MockBrain()).convene("   ")

    def test_negative_rounds_rejected(self):
        with self.assertRaises(ValueError):
            Council(MockBrain(), rounds=-1)

    def test_moderator_is_not_voting_member(self):
        self.assertEqual(MODERATOR.key, "moderator")
        self.assertNotIn(MODERATOR, AGENTS)


class MistralBrainTest(unittest.TestCase):
    def test_missing_api_key_raises_clear_error(self):
        previous = os.environ.pop("MISTRAL_API_KEY", None)
        try:
            with self.assertRaises(ValueError):
                MistralBrain()
        finally:
            if previous is not None:
                os.environ["MISTRAL_API_KEY"] = previous


if __name__ == "__main__":
    unittest.main()
