import csv
import json
from collections import Counter
from pathlib import Path

from evaluation.evaluator import (
    export_evaluations_csv, export_summary_csv, summarize_group,
)
from experiments.response_store import ResponseStore
from experiments.trial import Trial
from llm.prompts import PromptStrategy


class ResultAggregator:
    """Validate final records against the fixed plan; never contact an API."""

    def __init__(self, benchmark, results_root=None):
        self.benchmark = benchmark
        self.root = (Path(results_root) if results_root is not None
                     else ResponseStore.DEFAULT_PATH.parent)

    def collect(self):
        plan = {
            t.identifier: t
            for case in self.benchmark.dataset_loader.get_all_cases()
            for model in self.benchmark.models
            for strategy in PromptStrategy
            for t in [self.benchmark.create_trial(case['case_id'], strategy, model)]
        }
        records = []
        seen = set()
        owners = {}
        failures = Counter()
        completed = Counter()
        sources = self.root.iterdir() if self.root.exists() else []
        for folder in sorted(sources):
            if not folder.is_dir() or folder.name in {'final', 'combined', 'development', '__pycache__'}:
                continue
            local_models = set()

            def validate(trial):
                if trial.identifier not in plan:
                    raise ValueError(f'{folder.name}: trial does not match the fixed plan: {trial.case_id}')
                local_models.add(trial.model)
                if len(local_models) > 1:
                    raise ValueError(f'{folder.name}: more than one assigned model.')
                owner = owners.setdefault(trial.model, folder.name)
                if owner != folder.name:
                    raise ValueError(f'{trial.model} assigned to both {owner} and {folder.name}.')

            for record in ResponseStore(folder / 'responses.jsonl').load_all():
                trial = record.trial
                validate(trial)
                if trial.identifier in seen:
                    raise ValueError(f'Duplicate final trial: {folder.name}/{trial.case_id}/{trial.strategy}')
                seen.add(trial.identifier)
                records.append(record)
                completed[(trial.model, trial.strategy)] += 1

            path = folder / 'failures.jsonl'
            if path.exists():
                with path.open(encoding='utf-8') as file:
                    for line in file:                        
                        if line.strip():
                            trial = Trial(**json.loads(line)['trial'])
                            validate(trial)
                            failures[(trial.model, trial.strategy)] += 1

        planned = Counter((t.model, t.strategy) for t in plan.values())
        coverage = []
        for (model, strategy), count in sorted(planned.items()):
            done = completed[(model, strategy)]
            failed = failures[(model, strategy)]
            logged = done + failed
            coverage.append({
                'researcher': owners.get(model, 'unassigned'),
                'model': model, 'strategy': strategy,
                'planned': count, 'completed': done, 'missing': count - done,
                'logged_api_failures': failed,
                'logged_api_failure_pct': round(100 * failed / logged, 2) if logged else 'N/A',
            })
        return records, coverage

    def report(self):
        records, coverage = self.collect()
        report = self.benchmark.evaluator.evaluate_all(records)
        report['coverage'] = coverage
        return report

    def comparison_rows(self, report):
        """Show all planned model/strategy/category groups, including empty ones."""
        rows = []
        categories = self.benchmark.dataset_loader.get_category_counts()
        for coverage in report['coverage']:
            model, strategy = coverage['model'], coverage['strategy']
            subset = [e for e in report['evaluations'] if e.model == model and e.strategy == strategy]
            for category in ['all', *sorted(categories)]:
                group = subset if category == 'all' else [e for e in subset if e.category == category]
                planned = coverage['planned'] if category == 'all' else categories[category]
                stats = summarize_group(group)
                total = stats['total_trials']
                traps = stats['trap_trials']
                rows.append({
                    'researcher': coverage['researcher'], 'model': model,
                    'strategy': strategy, 'category': category,
                    'planned': planned, 'missing': planned - total,
                    **stats,
                    'json_success_pct': round(100 * (total - stats['invalid_json']) / total, 2) if total else None,
                    'failure_code_match_pct': round(100 * stats['trap_reason_identified'] / traps, 2) if traps else None,
                    'avg_elapsed_seconds': stats['avg_elapsed_seconds'] if total else None,
                })
        return rows

    @staticmethod
    def write_csv(path, rows):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows({k: 'N/A' if v is None else v for k, v in row.items()} for row in rows)
        return path

    def export(self):
        report = self.report()
        folder = self.root / 'combined'
        return (
            export_evaluations_csv(report['evaluations'], folder / 'evaluation_details.csv'),
            export_summary_csv(report, folder / 'evaluation_summary.csv'),
            self.write_csv(folder / 'coverage.csv', report['coverage']),
            self.write_csv(folder / 'comparison.csv', self.comparison_rows(report)),
        )
