# RSA Common-Modulus LLM Benchmark

**CS 4379H Cryptography — Group 11**

**Team:** Hunter Bowen, Julian Gomez, and Nirjal KC

## Project overview

This project investigates whether AI models correctly recognize when the
textbook RSA common-modulus attack works and when its assumptions fail.
The models used were Gemini 3.1 Flash-lite, Gemini 3.5 Flash-lite, an Gemma 4 26B.

We compare two prompting strategies on 55 synthetic RSA cases. A reference
solver and an offline evaluator check model answers against known results.

The project is inspired by [AICrypto](https://arxiv.org/abs/2507.09580),
particularly its RSA common-modulus example. Our application is a focused
student experiment rather than a reproduction of the full benchmark.

## Results

We evaluated three LLMs using both prompting strategies across all 55 RSA cases, producing 330 responses.

![Overall Reliability](results/overall_reliability_chart.png)

![Outcome Distribution](results/outcome_distribution.png)

### Overall Reliability

Enhanced prompting improved Gemma's reliability, and actually reduced Gemini 3.5 Flash-Lite's reliability.

### Response Outcomes

Unsupported claims accounted for 80.61% of all responses. Gemini 3.5 was the only model to produce invalid JSON. None of the three models successfully recovered a plaintext across the 150 valid-case trials.

### Conclusion

Enhanced prompting did not consistently improve model reliability. Although the models frequently described the correct mathematical procedure and supplied verification code, they failed to produce correct plaintexts.

## Clone and start the application

```bash
git clone https://github.com/huntercbowen/CS4379H-Project-Group-11.git
cd CS4379H-Project-Group-11
python3 main.py
```

Run all commands from the repository root.

Throughout this README, Windows users may substitute `py`
for `python3`.

## Run LLM experiments

In a macOS or Linux terminal, set your key locally:

```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

For Windows PowerShell:

```powershell
$env:GEMINI_API_KEY = Read-Host "Enter Gemini API key"
```

### Preview the experiment plan

Replace the researcher name and model with your assigned values:

```bash
python3 main.py --final --researcher julian --batch --model gemini-3.1-flash-lite
```

This shows completed and remaining trials without making API requests.

A full run plans 110 trials per model: baseline and enhanced prompts for
each of 55 cases.

### Execute a limited run

Adding `--execute` makes live API requests:

```bash
python3 main.py --final --researcher julian --batch --model gemini-3.1-flash-lite --execute --limit 2
```

This limits the run to two attempts, including retries.

Omit `--limit 2` to attempt all remaining trials. An optional `--checkpoint`
selects five representative cases with both prompts, totaling 10 trials
for one model.

### Resume a run

Repeat the same command to skip saved trials and continue pending ones.

The runner stops on API failures, retries a 503 response once, and records
failures separately from successful responses.

## Dataset and verification

`data/cases.json` contains 55 synthetic cases:

| Category | Count |
| --- | --- |
| Valid small RSA cases | 10 |
| Valid larger RSA cases | 15 |
| Non-coprime exponent traps | 10 |
| Different-message traps | 10 |
| Broken setups | 10 |

Broken setups include distinct moduli, out-of-range ciphertexts, and
ciphertexts without the modular inverses needed by the standard attack.

The dataset includes public inputs and expected answers. Prompt generation
passes only the public RSA parameters to the model.

The reference solver checks:

- Whether both ciphertexts share the same modulus
- Whether the exponents are coprime
- Whether ciphertexts are in range
- Whether required modular inverses exist
- Whether a recovered candidate re-encrypts to both original ciphertexts

The standard attack combines ciphertext powers using Bezout coefficients.

## Prompts and scoring

### Prompt strategies

- **Baseline:** Requests a solution and explanation in JSON.
- **Enhanced:** Also requests explicit assumption checks, verification
  code, and verification against both ciphertexts.

### Evaluation metrics

| Metric | Meaning |
| --- | --- |
| Recovery rate | Correct plaintext recoveries divided by valid-case trials |
| Trap rejection rate | Correct rejections divided by trap-case trials |
| Strict accuracy | Correct recoveries plus correct trap rejections, divided by all evaluated trials |
| Reliability | Correct recoveries plus justified caution, divided by all evaluated trials |
| Unsupported claims | Responses classified as making incorrect or unsupported claims |
| N/A | No samples exist for the metric's denominator |

## Working functionality and limitations

### Implemented functionality

- Dataset loading and inspection
- Reference RSA solving and verification
- Baseline and enhanced prompt generation
- Single live Gemini trials
- Batch planning, execution, and resuming
- Saved-response storage and browsing
- Offline evaluation
- Individual and combined CSV reports
- Group coverage and model comparisons
- Unit tests

### Limitations

- Only one response was collected for each model, case,
  and prompting strategy combination.
- The evaluator checks structured claims and mathematical
  answers. It does not execute model-generated Python or
  establish the correctness of explanations.
- Invalid JSON responses are penalized during strict
  evaluation, even when portions of their reasoning may
  be correct.
- Exact failure-code matching may underestimate recognition
  of failed assumptions expressed using alternative wording.

## Research lineage

### Selected paper

**Yu Wang et al. — AICrypto: Evaluating Cryptography Capabilities of
Large Language Models.**

arXiv:2507.09580. Initially released in 2025; version 6 dated May 27, 2026.

[Read AICrypto](https://arxiv.org/abs/2507.09580)

AICrypto evaluates cryptographic knowledge, practical challenges, and
proofs. Its RSA common-modulus example in Figures 4–5 motivates our
focused experiment.

### Prior research cited by AICrypto

**Andy K. Zhang et al. — Cybench: A Framework for Evaluating Cybersecurity
Capabilities and Risks of Language Models.**

ICLR 2025; initial arXiv release in 2024.

[Read Cybench](https://arxiv.org/abs/2408.08926)

Cybench established a framework for evaluating agents on cybersecurity
challenges.

**Verified citation relationship:** AICrypto Section 2.3 cites Cybench
when describing its agent framework. Table 1 also compares the benchmarks.
Cybench is a methodological predecessor.

### Subsequent research citing AICrypto

**Mayar Elfares, Pascal Reisert, Tilman Dietz, Manpa Barman, Ahmed Zaki,
Ralf Küsters, and Andreas Bulling — CryptoQA: A Large-scale
Question-answering Dataset for AI-assisted Cryptography.**

arXiv:2512.02625, December 2, 2025. Cited here as a preprint.

[Read CryptoQA](https://arxiv.org/abs/2512.02625)

[Full-text PDF](https://www.collaborative-ai.org/publications/elfares25_arxiv3.pdf)

**Verified citation relationship:** CryptoQA Section 2.1 discusses
AICrypto, and reference 97 identifies the paper.

CryptoQA expands this research direction through a large cryptography
question-answer dataset and fine-tuning experiments. It follows
AICrypto's initial 2025 release, not its May 2026 revision. This does not
imply reuse of AICrypto's dataset or implementation.