# Model assets

`weights.npz`, `vocabulary.json` and `labels.json` are lossless, non-executable exports from the original repository artifacts. Use `python scripts/export_model.py` from the model-export environment to regenerate them. `manifest.json` records the source SHA-256 digests and dimensions. The original artifacts remain in the repository for reproducibility; they are excluded from deployment.

The packaged `nltk_data/corpora/wordnet.zip` and `stopwords.zip` are the same local NLTK corpora used during offline validation. WordNet 3.0 contains Princeton University's license and copyright notice in its archive. Stopwords contains its source acknowledgement README. Corpus files are packaged to avoid runtime downloading. Consult the original NLTK data project for corpus-specific redistribution terms: https://github.com/nltk/nltk_data.

The classifier is not clinically validated. Neither the exported model nor the data provenance should be considered evidence of medical accuracy.
