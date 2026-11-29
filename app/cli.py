from llm.provider import LLMProviderError
from experiments.result_aggregator import ResultAggregator


class CLI:
    """Coordinate user actions and benchmark operations."""

    def __init__(self, dataset_loader, benchmark_service, ui):
        self.dataset_loader = dataset_loader
        self.benchmark = benchmark_service
        self.ui = ui
        self.aggregator = ResultAggregator(self.benchmark)

        self.actions = {
            "1": ("View dataset summary", self.view_dataset_summary),
            "2": ("List test cases", self.list_cases),
            "3": ("Inspect test case", self.inspect_case),
            "4": ("Run reference solver", self.run_reference_solver),
            "5": ("Generate LLM prompt", self.generate_prompt),
            "6": ("Run single LLM trial", self.run_single_trial),
            "7": ("Evaluate saved results (offline)", self.evaluate_saved_results),
            "8": ("Export evaluation CSV reports", self.export_evaluation_reports),
            "9": ("View saved responses", self.view_saved_responses),
            "10": ("View group experiment progress", self.view_group_progress),
            "11": ("Compare all researchers' results", self.compare_group_results),
            "12": ("Export combined research reports", self.export_group_reports),
        }

    def run(self):
        while True:
            self.ui.display_menu(self.actions)

            choice = self.ui.choose_menu_option()

            if choice == "0":
                self.ui.message("Exiting benchmark.")
                return

            action = self.actions.get(choice)

            if action is None:
                self.ui.message("Invalid option. Please try again.")
                continue

            _, handler = action
            handler()

    def select_case(self):
        case_id = self.ui.select_case_id()

        try:
            return self.dataset_loader.get_case(case_id)

        except KeyError:
            self.ui.message(f"Case not found: {case_id}")
            return None

    def view_dataset_summary(self):
        self.ui.display_summary(
            self.dataset_loader.get_all_cases(),
            self.dataset_loader.get_category_counts()
        )

    def list_cases(self):
        self.ui.display_cases(
            self.dataset_loader.get_all_cases()
        )

    def inspect_case(self):
        case = self.select_case()

        if case is not None:
            self.ui.display_case(case)

    def run_reference_solver(self):
        case = self.select_case()

        if case is not None:
            result, checks = self.benchmark.solve_case(
                case["case_id"]
            )

            self.ui.display_reference_result(
                case, result, checks
            )

    def generate_prompt(self):
        case = self.select_case()

        if case is None:
            return

        strategy = self.ui.select_strategy()

        if strategy is None:
            return

        prompt = self.benchmark.build_prompt(
            case["case_id"], strategy
        )

        self.ui.display_prompt(prompt)

    def run_single_trial(self):
        case = self.select_case()

        if case is None:
            return

        strategy = self.ui.select_strategy()

        if strategy is None:
            return

        model = self.ui.select_model(self.benchmark.models)

        if model is None:
            return

        case_id = case["case_id"]

        if not self.ui.confirm_trial(case_id, strategy, model):
            self.ui.message("Trial cancelled.")
            return

        trial = self.benchmark.create_trial(
            case_id, strategy, model
        )

        try:
            self.ui.message("\nSubmitting request...")

            result = self.benchmark.run_trial(trial)

        except (LLMProviderError, ValueError, OSError) as error:
            self.ui.message(f"\nTrial failed: {error}")
            return

        self.ui.message("\nResponse saved successfully.")
        self.ui.display_llm_response(result.response)

    def evaluate_saved_results(self):
        report = self.benchmark.evaluate_saved_results()

        if report is None:
            self.ui.message("\nNo saved trials found to evaluate.")
            return

        self.ui.display_evaluation_report(report)

    def export_evaluation_reports(self):
        exported = self.benchmark.export_evaluation_reports()

        if exported is None:
            self.ui.message("\nNo saved trials found to export.")
            return

        details_path, summary_path = exported
        self.ui.message(
            f"\nExported evaluation reports:\n"
            f"  - {details_path}\n"
            f"  - {summary_path}"
        )

    def view_saved_responses(self):
        """Browse previously recorded LLM responses."""

        results = self.benchmark.get_saved_results()

        if not results:
            self.ui.message("No saved responses found.")
            return

        selected = self.ui.select_saved_result(results)

        if selected is not None:
            self.ui.display_saved_result(selected)

    def view_group_progress(self):
        try:
            _, coverage = self.aggregator.collect()

            self.ui.display_group_progress(coverage)

        except (OSError, ValueError, KeyError, TypeError) as error:
            self.ui.message(f"Could not read group results: {error}")


    def compare_group_results(self):
        try:
            report = self.aggregator.report()

            self.ui.display_group_progress(
                report["coverage"]
            )

            self.ui.display_group_comparison(
                self.aggregator.comparison_rows(report)
            )

            if report["evaluations"]:
                self.ui.display_evaluation_report(report)

        except (OSError, ValueError, KeyError, TypeError) as error:
            self.ui.message(f"Could not compare group results: {error}")


    def export_group_reports(self):
        try:
            paths = self.aggregator.export()

            self.ui.message(
                "\nCombined reports:\n"
                + "\n".join(str(p) for p in paths)
            )

        except (OSError, ValueError, KeyError, TypeError) as error:
            self.ui.message(f"Could not export group results: {error}")
