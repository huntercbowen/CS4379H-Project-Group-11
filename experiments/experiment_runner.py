import json
import time
from dataclasses import asdict
from datetime import datetime, timezone

from llm.prompts import PromptStrategy
from llm.provider import LLMProviderError


class ExperimentRunner:
    """Plan, execute and resume sequential benchmark trials."""

    CHECKPOINT_CASES = (
        "CASE-001", "CASE-011", "CASE-026", "CASE-036", "CASE-046"
    )

    def __init__(self, benchmark, sleep=time.sleep):
        self.benchmark = benchmark
        self.store = benchmark.response_store
        self.sleep = sleep
        self.failure_path = self.store.file_path.with_name("failures.jsonl")

    def plan(self):
        case_ids = [c["case_id"] for c in self.benchmark.dataset_loader.get_all_cases()]
        ordered = [c for c in self.CHECKPOINT_CASES if c in case_ids]
        ordered += [c for c in case_ids if c not in ordered]
        return [
            self.benchmark.create_trial(case_id, strategy, model)
            for case_id in ordered
            for model in self.benchmark.models
            for strategy in PromptStrategy
        ]

    def pending(self, plan):
        completed = self.store.get_completed_trials()
        if not completed <= {trial.identifier for trial in plan}:
            raise ValueError("Saved trials do not match the current experiment plan. Do not mix configurations.")
        return [t for t in plan if t.identifier not in completed]

    def select_pending(self, plan, model=None, checkpoint=False):
        return [
            t for t in self.pending(plan)
            if (model is None or t.model == model)
            and (not checkpoint or t.case_id in self.CHECKPOINT_CASES)
        ]

    def log_failure(self, trial, error, attempt):
        record = {
            "trial": asdict(trial),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "attempt_in_run": attempt,
            "status_code": error.status_code,
            "error": str(error),
        }
        self.failure_path.parent.mkdir(parents=True, exist_ok=True)
        with self.failure_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")

    def run(self, plan, model=None, limit=None, delay=6, checkpoint=False, emit=print):
        pending = self.select_pending(plan, model, checkpoint)
        attempts = saved = 0
        try:
            for trial in pending:
                for retry in range(2):
                    if limit is not None and attempts >= limit:
                        return attempts, saved, "Attempt limit reached."
                    if attempts:
                        self.sleep(delay)
                    attempts += 1
                    emit(f"[{attempts}] {trial.case_id} | {trial.model} | {trial.strategy}")
                    try:
                        self.benchmark.run_trial(trial)
                    except LLMProviderError as error:
                        self.log_failure(trial, error, attempts)
                        emit(f"API failure: {error}")
                        if (error.status_code == 503 and retry == 0
                                and (limit is None or attempts < limit)):
                            emit("Retrying once after 30 seconds.")
                            self.sleep(30)
                            continue
                        return attempts, saved, "Stopped on API failure; rerun to resume."
                    saved += 1
                    emit("Saved.")
                    break
        except KeyboardInterrupt:
            return attempts, saved, "Interrupted; rerun to resume."
        return attempts, saved, "Selected trials complete."