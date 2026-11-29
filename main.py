import argparse
import math
import re

from app.cli import CLI
from app.console_ui import ConsoleUI
from app.benchmark_service import BenchmarkService
from dataset.dataset_loader import DatasetLoader
from llm.prompts import PromptBuilder
from llm.gemini_provider import GeminiProvider
from experiments.response_store import ResponseStore
from experiments.experiment_runner import ExperimentRunner


def researcher_name(value):
    """Validate a safe, unique directory name."""
    if (not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}", value)
            or value in {"final", "combined", "development", "con", "prn", "aux", "nul"}
            or re.fullmatch(r"(?:com|lpt)[0-9]", value)):
        raise argparse.ArgumentTypeError("Use a unique lowercase researcher name (letters, numbers, hyphens or underscores).")
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--researcher", type=researcher_name)
    parser.add_argument("--batch", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--checkpoint", action="store_true")
    parser.add_argument("--model", choices=GeminiProvider.SUPPORTED_MODELS)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--delay", type=float, default=6)
    args = parser.parse_args()

    if args.final != (args.researcher is not None):
        parser.error("--final and --researcher must be used together.")
    if args.batch and (not args.final or not args.model):
        parser.error("Batch runs require --final, --researcher and one --model.")
    if not args.batch and (args.execute or args.checkpoint or args.model or args.limit is not None):
        parser.error("Batch controls require --batch.")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive.")
    if not math.isfinite(args.delay) or args.delay < 0:
        parser.error("--delay must be finite and nonnegative.")

    try:
        dataset_loader = DatasetLoader()
        if args.final:
            path = ResponseStore.DEFAULT_PATH.parent / args.researcher / "responses.jsonl"
            store = ResponseStore(path)
        else:
            store = ResponseStore()

        benchmark = BenchmarkService(
            dataset_loader=dataset_loader,
            prompt_builder=PromptBuilder(),
            provider_factory=GeminiProvider,
            models=(args.model,) if args.batch else GeminiProvider.SUPPORTED_MODELS,
            response_store=store,
        )
        print(f"Results file: {store.file_path}")

        if not args.batch:
            cli = CLI(dataset_loader, benchmark, ConsoleUI())
            if args.final:
                # Final interactive mode is for offline evaluation/demo only.
                cli.actions.pop("6", None)
                print("Final results mode: offline; no API requests.")
            cli.run()
            return 0

        runner = ExperimentRunner(benchmark)
        plan = runner.plan()
        pending = runner.pending(plan)
        records = store.load_all()
        print(f"Researcher: {args.researcher}")
        print(f"Assigned model: {args.model}")
        print(f"Completed: {len(plan) - len(pending)}/{len(plan)}")
        print(f"Saved total tokens: {sum(r.response.total_tokens for r in records)}")
        selected = runner.select_pending(plan, args.model, args.checkpoint)
        print(f"Selected remaining trials: {len(selected)}")
        if not args.execute:
            print("Plan only. No API requests made.")
            return 0

        print(f"Attempt limit: {args.limit if args.limit is not None else 'all remaining, plus retries'}")
        attempts, saved, reason = runner.run(
            plan, model=args.model, limit=args.limit, delay=args.delay,
            checkpoint=args.checkpoint
        )
        print(f"{reason} Attempts: {attempts}; newly saved: {saved}.")
        print(f"Total completed: {len(plan) - len(runner.pending(plan))}/{len(plan)}")
        return 0 if reason == "Selected trials complete." else 1

    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Stopped: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())