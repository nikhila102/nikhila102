# Vendor research with cited comparisons

Which monthly price should a buyer use when two documents disagree? This offline Python demo leaves the price blank and returns both quotes for review.

## Try it

Use Python 3.10+ with the standard library. No API keys or downloads are needed after cloning.

```sh
git clone https://github.com/nikhila102/nikhila102.git
cd nikhila102/vendor-research
python research.py "monthly subscription price"
python research.py "cloud storage capacity"
python -m unittest -v
```

| Synthetic vendor | Monthly subscription price | Cloud storage capacity |
| --- | --- | --- |
| Aster | 35 USD (A2) | 200 GB (A1) |
| Birch | Conflict between 20 USD (B2) and 25 USD (B3) | 150 GB (B1) |
| Cedar | 15 USD (C1) | Missing |

## How to interpret the JSON

BM25 ranks field labels by word overlap and rarity. Inspect `candidates` to see the search order. All positive matches reach verification so a lower-ranked contradiction cannot be hidden by a top result. The verifier requires identical sets of normalized field words. Cedar's backup storage appears in search but cannot fill the cloud storage field.

Each vendor has a status, a nullable value and verbatim evidence. Scores reflect search relevance only. A match means the supplied excerpts agree, without verifying their truth.

Edit `DOCS` in [research.py](research.py) to experiment with new fictional records. Use unique IDs and one English field per excerpt in the form `label: value`. Values use literal string comparison, so equivalent units can trigger conflicts. Synonyms and free-form questions are unsupported. This is a deterministic retrieval baseline with seven synthetic excerpts and no live web search or LLM.
