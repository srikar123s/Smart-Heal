"""Verify the deployable NumPy runtime against saved original Torch outputs."""
from pathlib import Path
import unittest
import numpy as np
from backend.inference import get_classifier


class GoldenParityTests(unittest.TestCase):
    def test_original_reference_logits(self):
        classifier = get_classifier()
        path = Path(__file__).resolve().parent / 'fixtures' / 'model_reference.npz'
        with np.load(path, allow_pickle=False) as fixture:
            ids, expected = fixture['ids'], fixture['logits']
        for case, reference in zip(ids, expected):
            actual = classifier.logits(case)
            np.testing.assert_allclose(actual, reference, rtol=2e-5, atol=2e-5)
            np.testing.assert_array_equal(np.argsort(actual)[-3:][::-1], np.argsort(reference)[-3:][::-1])


if __name__ == '__main__':
    unittest.main()
