"""One-time offline export of the original trusted artifacts. No retraining."""
from pathlib import Path
import hashlib
import json
import pickle
import pickletools

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'backend' / 'assets'


class SimpleTokenizer:
    pass


class TokenizerReader(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ('__main__', 'SimpleTokenizer'):
            return SimpleTokenizer
        raise pickle.UnpicklingError(f'Unexpected class: {module}.{name}')


def main():
    with (ROOT / 'tokenizer (1).pkl').open('rb') as file:
        vocab = TokenizerReader(file).load().word2idx
    # The supplied label encoder stores a contiguous little-endian Unicode array.
    # Extract its data without executing the scikit-learn pickle.
    label_bytes = (ROOT / 'label_encoder (1).pkl').read_bytes()
    operations = list(pickletools.genops(label_bytes))
    assert any(arg == 'U58' for _, arg, _ in operations)
    raw = next(arg for _, arg, _ in operations if isinstance(arg, bytes) and len(arg) > 1000)
    labels = np.frombuffer(raw, dtype='<U58').tolist()
    state = torch.load(ROOT / 'disease3_model.pt', map_location='cpu', weights_only=True)
    assert tuple(state['embedding.weight'].shape) == (len(vocab), 64)
    assert tuple(state['fc.weight'].shape) == (len(labels), 64)
    assert sorted(vocab.values()) == list(range(len(vocab)))
    TARGET.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(TARGET / 'weights.npz', **{key: value.detach().cpu().numpy() for key, value in state.items()})
    (TARGET / 'vocabulary.json').write_text(json.dumps(vocab, ensure_ascii=False), encoding='utf-8')
    (TARGET / 'labels.json').write_text(json.dumps(labels, ensure_ascii=False), encoding='utf-8')
    files = ['disease3_model.pt', 'tokenizer (1).pkl', 'label_encoder (1).pkl']
    (TARGET / 'manifest.json').write_text(json.dumps({
        'source_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files},
        'vocabulary_size': len(vocab), 'classes': len(labels), 'sequence_length': 30,
        'parameters': sum(t.numel() for t in state.values()),
        'inference_contract': 'original singleton inference; sequence-first encoder receives batch-first-shaped tensor',
    }, indent=2), encoding='utf-8')
    print(f'Exported {len(vocab)} tokens, {len(labels)} labels and {sum(t.numel() for t in state.values())} parameters.')


if __name__ == '__main__':
    main()
