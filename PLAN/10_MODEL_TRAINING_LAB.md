# 10 — Model Training Lab
## Strategy
Start with provider APIs or local base models. Use Prompt/Rule/RAG if adequate. Fine-tune only when repeated task evidence, licensed training data and a held-out evaluation set exist. LoRA/QLoRA are preferred where suitable.

## Storage
XL-PRIME-MODELS contains base model references, adapters, checkpoints, datasets, evaluations and registry manifests. Private weights/datasets/checkpoints never enter GitHub.

## Dataset governance
Record source and license; screen sensitive data; separate train/validation/test; check duplicates/contamination; record version and hash; define retention/deletion.

## Pipeline
Approve dataset → preprocess → select base model → configure training → check GPU → train/checkpoint → evaluate → security review → Owner approve → register → staged deploy.

## Evaluation
Task quality, instruction adherence, factuality, safety, latency, cost, memory leakage and regression against baseline. Thresholds must be defined before training.

## Hardware
Colab GPU is variable and session-limited; checkpoint regularly. Large models may need cloud GPU. Termux is a lightweight runtime, not a general GPU training platform.

## Tests
Dataset provenance required; checkpoint resume works; artifact checksum verified; failed evaluation blocks deployment; rollback restores prior model.
