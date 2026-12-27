"""Immutable, lightweight CPU inference for the original trained classifier.

The original TransformerEncoderLayer used sequence-first attention with a
batch-first-shaped input (1, 30, 64). For a single request the attention
sequence has length one. Its softmax is exactly one; only the V projection
and output projection remain. This is intentional compatibility, not a model
correction. Do not batch inputs or change the attention layout without
retraining/validation against the original data.
"""
from functools import lru_cache
from pathlib import Path
import json
import re
from threading import Lock

import numpy as np
import nltk
from nltk.corpus import stopwords, wordnet
from nltk.stem import WordNetLemmatizer

ASSETS = Path(__file__).resolve().parent / 'assets'
nltk.data.path.insert(0, str(ASSETS / 'nltk_data'))
_preprocessing_lock = Lock()  # NLTK lazy corpus initialization is not thread-safe.


@lru_cache(maxsize=1)
def resources():
    return set(stopwords.words('english')), WordNetLemmatizer()


def get_synonyms(word):
    synonyms = set()
    for syn in wordnet.synsets(word):
        for lemma in syn.lemmas():
            synonym = lemma.name().replace('_', ' ')
            if synonym != word:
                synonyms.add(synonym)
    return list(synonyms)


def clean_text(text):
    # Preserve original punctuation, stopword, lemma and synonym semantics.
    with _preprocessing_lock:
        stop_words, lemmatizer = resources()
        words = re.sub(r'[^a-zA-Z\s,]', '', text.lower()).split()
        filtered = []
        for word in words:
            if word not in stop_words:
                lemma = lemmatizer.lemmatize(word)
                filtered.append(lemma)
                filtered.extend(get_synonyms(lemma)[:1])
        return ' '.join(filtered)


def linear(x, weight, bias):
    return x @ weight.T + bias


def layer_norm(x, weight, bias):
    mean = x.mean(axis=-1, keepdims=True)
    delta = x - mean
    variance = (delta * delta).mean(axis=-1, keepdims=True)
    return (delta / np.sqrt(variance + np.float32(1e-5))) * weight + bias


class Classifier:
    def __init__(self):
        self.vocab = json.loads((ASSETS / 'vocabulary.json').read_text(encoding='utf-8'))
        self.labels = json.loads((ASSETS / 'labels.json').read_text(encoding='utf-8'))
        with np.load(ASSETS / 'weights.npz', allow_pickle=False) as data:
            self.weights = {name: data[name] for name in data.files}
        assert self.weights['embedding.weight'].shape == (len(self.vocab), 64)
        assert self.weights['fc.weight'].shape == (len(self.labels), 64)
        for array in self.weights.values():
            array.flags.writeable = False

    def encode(self, cleaned):
        ids = [self.vocab.get(token, 1) for token in cleaned.split()][:30]
        return np.array(ids + [0] * (30 - len(ids)), dtype=np.int64)

    def logits(self, ids):
        if ids.shape != (30,):
            raise ValueError('Only one 30-token sequence is supported')
        w = self.weights
        x = w['embedding.weight'][ids] + w['pos_embedding'][0]
        for index in range(2):
            p = f'transformer.layers.{index}.'
            value = linear(x, w[p + 'self_attn.in_proj_weight'][128:], w[p + 'self_attn.in_proj_bias'][128:])
            attention = linear(value, w[p + 'self_attn.out_proj.weight'], w[p + 'self_attn.out_proj.bias'])
            x = layer_norm(x + attention, w[p + 'norm1.weight'], w[p + 'norm1.bias'])
            ff = linear(np.maximum(linear(x, w[p + 'linear1.weight'], w[p + 'linear1.bias']), 0), w[p + 'linear2.weight'], w[p + 'linear2.bias'])
            x = layer_norm(x + ff, w[p + 'norm2.weight'], w[p + 'norm2.bias'])
        return linear(x.mean(axis=0), w['fc.weight'], w['fc.bias'])

    def predict(self, symptoms):
        cleaned = clean_text(symptoms)
        ids = self.encode(cleaned)
        logits = self.logits(ids)
        probs = np.exp(logits - logits.max())
        probs /= probs.sum()
        top = np.argsort(probs)[-3:][::-1]
        return {
            'top_3_diseases': [
                {'disease': self.labels[i], 'score': float(probs[i]), 'confidence': f'{probs[i]:.1%}'}
                for i in top
            ],
            'limited_input': bool(not np.any(ids > 1)),
            'truncated': len(cleaned.split()) > 30,
        }


@lru_cache(maxsize=1)
def get_classifier():
    return Classifier()
