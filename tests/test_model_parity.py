"""Optional original PyTorch comparison; not deployed. Run with Torch installed."""
import unittest
from pathlib import Path
import torch
import numpy as np

from backend.inference import get_classifier, clean_text


class OriginalTransformer(torch.nn.Module):
    def __init__(self, vocab_size, num_classes):
        super().__init__()
        self.embedding = torch.nn.Embedding(vocab_size, 64)
        self.pos_embedding = torch.nn.Parameter(torch.randn(1, 30, 64))
        layer = torch.nn.TransformerEncoderLayer(d_model=64, nhead=4, dim_feedforward=128)
        self.transformer = torch.nn.TransformerEncoder(layer, num_layers=2)
        self.fc = torch.nn.Linear(64, num_classes)

    def forward(self, x):
        embed = self.embedding(x) + self.pos_embedding[:, :x.size(1), :]
        return self.fc(self.transformer(embed).mean(dim=1))


class ParityTests(unittest.TestCase):
    def test_logits_and_rank_equivalence(self):
        torch.set_num_threads(1)
        classifier = get_classifier()
        reference = OriginalTransformer(len(classifier.vocab), len(classifier.labels))
        root = Path(__file__).resolve().parents[1]
        reference.load_state_dict(torch.load(root / 'disease3_model.pt', map_location='cpu', weights_only=True))
        reference.eval()
        rng = np.random.default_rng(1729)
        cases = [classifier.encode(clean_text(text)) for text in ['fever and cough', 'no fever or cough', 'headache', 'zzzxxyy', 'fever for 2 days', '']]
        cases += [rng.integers(0, len(classifier.vocab), 30, dtype=np.int64) for _ in range(30)]
        max_logit_delta = max_prob_delta = 0.0
        with torch.inference_mode():
            for ids in cases:
                expected = reference(torch.tensor(ids[None, :]))[0]
                actual = classifier.logits(ids)
                diff = float(np.max(np.abs(expected.numpy() - actual)))
                max_logit_delta = max(max_logit_delta, diff)
                np.testing.assert_allclose(actual, expected.numpy(), rtol=2e-5, atol=2e-5)
                actual_probs = np.exp(actual - actual.max()); actual_probs /= actual_probs.sum()
                expected_probs = torch.softmax(expected, dim=0).numpy()
                max_prob_delta = max(max_prob_delta, float(np.max(np.abs(expected_probs - actual_probs))))
                np.testing.assert_array_equal(np.argsort(actual_probs)[-3:][::-1], np.argsort(expected_probs)[-3:][::-1])
        print(f'Parity: {len(cases)} inputs; max logit delta={max_logit_delta:.8g}; max probability delta={max_prob_delta:.8g}; all top-3 rankings matched.')


if __name__ == '__main__':
    unittest.main()
