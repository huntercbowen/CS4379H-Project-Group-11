import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from app.benchmark_service import BenchmarkService
from dataset.dataset_loader import DatasetLoader
from experiments.experiment_runner import ExperimentRunner
from experiments.response_store import ResponseStore
from llm.gemini_provider import GeminiProvider
from llm.prompts import PromptBuilder
from llm.provider import LLMProviderError, LLMResponse


class TestExperimentRunner(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = ResponseStore(Path(tmp.name) / "responses.jsonl")
        self.provider = Mock()
        self.provider.generate.return_value = LLMResponse(
            "mock", "mock-model", "{}", 0.1
        )
        self.service = BenchmarkService(
            DatasetLoader(), PromptBuilder(), lambda: self.provider,
            GeminiProvider.SUPPORTED_MODELS, self.store
        )
        self.runner = ExperimentRunner(self.service, sleep=Mock())
        self.plan = self.runner.plan()

    def run_batch(self, **kwargs):
        return self.runner.run(self.plan, emit=lambda _: None, **kwargs)

    def test_plan(self):
        self.assertEqual(len(self.plan), 330)
        self.assertEqual(len({t.identifier for t in self.plan}), 330)
        self.assertEqual(len(self.runner.select_pending(self.plan, checkpoint=True)), 30)
        self.assertEqual(self.provider.generate.call_count, 0)

    def test_resume_and_full_run(self):
        self.run_batch(limit=2)
        self.assertEqual(len(self.store.load_all()), 2)
        self.run_batch()
        self.assertEqual(len(self.store.load_all()), 330)
        self.run_batch()
        self.assertEqual(self.provider.generate.call_count, 330)

    def test_retry_503(self):
        self.provider.generate.side_effect = [
            LLMProviderError("Busy", status_code=503),
            self.provider.generate.return_value
        ]
        attempts, saved, _ = self.run_batch(limit=2)
        self.assertEqual((attempts, saved), (2, 1))
        self.assertTrue(self.runner.failure_path.exists())

    def test_stop_429(self):
        self.provider.generate.side_effect = LLMProviderError("Quota", status_code=429)
        attempts, saved, _ = self.run_batch()
        self.assertEqual((attempts, saved), (1, 0))
        self.assertEqual(len(self.runner.pending(self.plan)), 330)

    def test_interrupt(self):
        self.provider.generate.side_effect = [self.provider.generate.return_value, KeyboardInterrupt()]
        attempts, saved, _ = self.run_batch()
        self.assertEqual((attempts, saved), (2, 1))
        self.assertEqual(len(self.runner.pending(self.plan)), 329)

    def test_model_filter(self):
        model = self.service.models[0]
        self.run_batch(model=model, checkpoint=True)
        self.assertEqual(len(self.store.load_all()), 10)
        self.assertTrue(all(r.trial.model == model for r in self.store.load_all()))

    def test_retry_budget(self):
        self.provider.generate.side_effect = LLMProviderError("Busy", status_code=503)
        attempts, saved, _ = self.run_batch(limit=1)
        self.assertEqual((attempts, saved), (1, 0))

    def test_configuration_mismatch(self):
        self.run_batch(limit=1)
        with self.assertRaises(ValueError):
            self.runner.pending(self.plan[1:])

    def test_assigned_model_complete_and_resume(self):
        model = "gemini-3.6-flash"
        self.service.models = (model,)
        plan = self.runner.plan()
        self.assertEqual(len(plan), 110)
        self.assertEqual(self.runner.run(plan, emit=lambda _: None)[:2], (110, 110))
        self.assertEqual(self.runner.run(plan, emit=lambda _: None)[:2], (0, 0))
        self.assertEqual(self.provider.generate.call_count, 110)
        self.assertTrue(all(r.trial.model == model for r in self.store.load_all()))


class TestResearcherCLI(unittest.TestCase):
    def test_researcher_separation_and_offline_preview(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch
        from main import main

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(ResponseStore, "DEFAULT_PATH", root / "development.jsonl"), \
                 patch.object(GeminiProvider, "generate") as generate, \
                 patch("experiments.experiment_runner.time.sleep"), \
                 patch.object(GeminiProvider, "__init__", return_value=None):
                generate.return_value = LLMResponse("mock", "mock-model", "{}", 0.1)

                def invoke(researcher, model, execute=False):
                    argv = ["main.py", "--final", "--researcher", researcher,
                            "--batch", "--model", model]
                    if execute:
                        argv += ["--execute", "--limit", "1", "--delay", "0"]
                    out = StringIO()
                    with patch("sys.argv", argv), redirect_stdout(out):
                        result = main()
                    return result, out.getvalue()

                code, output = invoke("hunter", "gemini-3.6-flash")
                self.assertEqual(code, 0)
                self.assertIn("Selected remaining trials: 110", output)
                generate.assert_not_called()
                invoke("hunter", "gemini-3.6-flash", True)
                invoke("nirjal", "gemini-3.1-flash-lite", True)
                self.assertEqual(generate.call_count, 2)
                hunter = ResponseStore(root / "hunter" / "responses.jsonl").load_all()