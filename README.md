# RSA Common-Modulus LLM Benchmark

**CS 4379H Cryptography — Group 11**

**Team:** Hunter Bowen, Julian Gomez, and Nirjal KC

## Project overview

This project investigates whether AI models correctly recognize when the
textbook RSA common-modulus attack works and when its assumptions fail.
The two models used were Gemini 3.1 Flash-lite and Gemini 3.5 Flash-lite.

We compare two prompting strategies on 55 synthetic RSA cases. A reference
solver and an offline evaluator check model answers against known results.

The project is inspired by [AICrypto](https://arxiv.org/abs/2507.09580),
particularly its RSA common-modulus example. Our application is a focused
student experiment rather than a reproduction of the full benchmark.

## 1. Requirements

- Python 3.10 or newer
- Git
- A Gemini API key and internet access only for live model requests

The application uses Python's standard library. No additional packages,
installation commands, build step, or web deployment are required.

The current test suite passes on Python 3.13.7 in macOS and Python 3.12.14 in Linux.

## 2. Clone and start the application

```bash
git clone https://github.com/huntercbowen/CS4379H-Project-Group-11.git
cd CS4379H-Project-Group-11
python3 main.py
```

Run all commands from the repository root.

If your system uses `python` for Python 3, substitute `python` for `python3`.

### Windows (PowerShell)

```powershell
git clone https://github.com/huntercbowen/CS4379H-Project-Group-11.git
cd CS4379H-Project-Group-11
py main.py
```

Run the unit tests using:

```powershell
py -m unittest discover -v
```

Throughout this README, Windows users may substitute `py`
for `python3`.

## 3. Run the demonstration

### Step 1: Run the unit tests

From the repository root:

```bash
python3 -m unittest discover -v
```

### Step 2: Start the application

```bash
python3 main.py
```

Windows users may substitute `py` for `python3`.

### Step 3: Demonstrate the application offline

| Step | Menu input | Expected output |
| --- | --- | --- |
| View dataset summary | `1` | 55 cases across five categories |
| List test cases | `2` | Available RSA test cases |
| Inspect a case | `3` | RSA parameters and expected results |
| Solve a valid case | `4`, then `CASE-001` | Plaintext `28523`, decoded text `ok`, and PASS |
| Check a trap case | `4`, then `CASE-026` | Exponent GCD of 5 and correct attack rejection |
| Generate an LLM prompt | `5` | Baseline or enhanced prompt |
| View experimental coverage | `10` | Completed and remaining trials |
| Compare experimental results | `11` | Model and prompting strategy comparisons |
| Export combined reports | `12` | Generated CSV reports |
| Exit | `0` | Return to the terminal |

The completed experiments contain 220 responses across
Gemini 3.1 Flash-Lite and Gemini 3.5 Flash-Lite.

### Step 4: Run your own live LLM trial

Live trials require internet access, a Gemini API key,
and sufficient API quota.

An API key can be obtained from:

https://aistudio.google.com/apikey

Exit the application before configuring your API key.

For macOS or Linux:

```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

For Windows PowerShell:

```powershell
$env:GEMINI_API_KEY = Read-Host "Enter Gemini API key"
```

Restart the application from the same terminal:

```bash
python3 main.py
```

Select option `6` to run a live LLM trial.

1. Select an RSA test case.
2. Select an available Gemini model.
3. Select the baseline or enhanced prompting strategy.
4. Confirm the trial when prompted.
5. Review the generated response.

The application saves the response for offline evaluation.

Select option `7` to evaluate saved responses, option `8`
to export evaluation reports, or option `9` to browse
previously saved responses.

### Recommended demonstration cases

| Case | Purpose |
| --- | --- |
| CASE-001 | Valid small RSA common-modulus attack |
| CASE-011 | Valid larger RSA common-modulus attack |
| CASE-026 | Non-coprime exponent trap |
| CASE-036 | Different-message trap |
| CASE-046 | Broken RSA setup |

Live requests may fail because of provider availability
or API quota restrictions.

### Response storage

By default, individual live trials are saved to:

results/development.jsonl

## 4. Menu guide

| Option | Function |
| --- | --- |
| 1 | View dataset summary |
| 2 | List test cases |
| 3 | Inspect a test case |
| 4 | Run the reference RSA solver |
| 5 | Generate a baseline or enhanced prompt |
| 6 | Run and save one live LLM trial |
| 7 | Evaluate the selected response file offline |
| 8 | Export its evaluation CSV reports |
| 9 | Browse its saved responses |
| 10 | View group experiment progress |
| 11 | Compare researchers' results |
| 12 | Export combined final-result reports |
| 0 | Exit |

Option 6 requires an API key. The other options can operate offline.

### Compare the group

Options 10–12 scan researcher directories under `results/`. They exclude
the development examples.

Option 12 exports:

```text
results/combined/evaluation_details.csv
results/combined/evaluation_summary.csv
results/combined/coverage.csv
results/combined/comparison.csv
```

Check completion counts before interpreting model comparisons.

### Final experimental coverage

The original benchmark configuration planned 330 trials:

55 cases × 2 prompting strategies × 3 models.

The completed study contains 220 responses:

55 cases × 2 prompting strategies × 2 models.

The group progress display may still report 220/330 because
Gemini 3.6 Flash remains in the application's configured
experiment plan.

Gemini 3.6 Flash was not completed because of API quota and
availability restrictions. Its accuracy is unmeasured (N/A),
not zero.

The final research analysis compares only the two completed
model experiments.

## 5. Run new Gemini experiments

Skip this section to reproduce the offline demonstration.

Live requests require:

- A Gemini API key
- Internet access
- Access to the selected model
- Sufficient API quota

In a macOS or Linux terminal, set your key locally:

```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

For Windows PowerShell:

```powershell
$env:GEMINI_API_KEY = Read-Host "Enter Gemini API key"
```

The application reads the environment variable directly. Creating a
`.env` file alone does not configure it. Never commit API credentials.

### Preview the experiment plan

Replace the researcher name and model with your assigned values:

```bash
python3 main.py --final --researcher julian --batch --model gemini-3.1-flash-lite
```

This shows completed and remaining trials without making API requests.

A full run plans 110 trials per model: baseline and enhanced prompts for
each of 55 cases.

The model name above is an example configured in the code. Its presence
does not guarantee current provider access or availability.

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

Keep the researcher name, assigned model, dataset, and prompts unchanged
when resuming.

The runner stops on API failures, retries a 503 response once, and records
failures separately from successful responses.

Files are stored at:

```text
results/<researcher>/responses.jsonl
results/<researcher>/failures.jsonl
```

For all available command-line options:

```bash
python3 main.py --help
```

## 6. Dataset and verification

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
The RSA parameters and seeded generation are for educational experiments,
not production encryption.

## 7. Prompts and scoring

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

Justified caution can include an explained abstention. Reliability is
therefore not equivalent to plaintext recovery accuracy.

A measured zero remains `0.0%`. An unmeasured percentage is shown as `N/A`
in terminal output and summary CSV reports.

## 8. Working functionality and limitations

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

- The original experiment targeted three Gemini models.
  API quota restrictions and service availability limited
  the completed study to two models and 220 responses.
- Only one response was collected for each model, case,
  and prompting strategy combination.
- The two completed models belong to the same model family,
  limiting generalization to other LLM architectures.
- The synthetic dataset is publicly available, so the models may
  have already been exposed to the benchmark cases.
- The evaluator checks structured claims and mathematical
  answers. It does not execute model-generated Python or
  establish the correctness of explanations.
- Invalid JSON responses are penalized during strict
  evaluation, even when portions of their reasoning may
  be correct.
- Exact failure-code matching may underestimate recognition
  of failed assumptions expressed using alternative wording.
- API availability, server congestion, and parallel requests
  may influence response-time measurements.
- Live model responses can vary. Reproducibility relies on
  evaluating saved responses with the same code and dataset.

## 9. Research lineage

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

## 10. AI assistance and audit

[AI_AUDIT.md](AI_AUDIT.md) records AI assistance, verification methods,
outcomes, and responsible team members.

The log must cover work actually performed across these roles:

- Reviewer
- Archaeologist
- Student Researcher
- Reproducibility Checker
- Quanta Correspondent

Each member should record their own AI assistance and actual checks.
Pending verification is not equivalent to verified correctness.