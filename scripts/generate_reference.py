"""Create a small immutable reference fixture from the original Torch model."""
from pathlib import Path
import numpy as np
import torch

from backend.inference import get_classifier, clean_text
from tests.test_model_parity import OriginalTransformer


def main():
    torch.set_num_threads(1)
    classifier = get_classifier()
    root = Path(__file__).resolve().parents[1]
    reference = OriginalTransformer(len(classifier.vocab), len(classifier.labels))
    reference.load_state_dict(torch.load(root / 'disease3_model.pt', map_location='cpu', weights_only=True))
    reference.eval()
    examples = ['fever and cough', 'no fever or cough', 'headache', 'zzzxxyy', 'fever for 2 days', '']
    ids = [classifier.encode(clean_text(text)) for text in examples]
    rng = np.random.default_rng(1729)
    ids += [rng.integers(0, len(classifier.vocab), 30, dtype=np.int64) for _ in range(30)]
    with torch.inference_mode():
        logits = np.stack([reference(torch.tensor(case[None, :]))[0].numpy() for case in ids])
    path = root / 'tests' / 'fixtures' / 'model_reference.npz'
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, ids=np.stack(ids), logits=logits)
    print(f'Saved {len(ids)} original model reference sequences to {path.name}.')


if __name__ == '__main__':
    main()
