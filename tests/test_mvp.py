import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from michael_kearns_capstone.models import SalesInputs, example_inputs, valid_url
from michael_kearns_capstone.workflow import run_sales_workflow, message_text


class StarterTests(unittest.TestCase):
    def test_demo(self):
        result = run_sales_workflow(example_inputs())
        self.assertIn("NOT VERIFIED RESEARCH", result.report)
        self.assertIn("No sources retrieved", result.report)
        self.assertIn("https://example.com", result.report)
        self.assertFalse(result.tool_called)

    def test_demo_alert_keywords_matched_and_unmatched(self):
        base = example_inputs()
        matched_inputs = SalesInputs(
            product_name=base.product_name,
            company_url=base.company_url,
            product_category=base.product_category,
            competitors=base.competitors,
            value_proposition=base.value_proposition,
            target_customer=base.target_customer,
            product_doc_text=base.product_doc_text,
            alert_keywords=("analytics", "nonexistent_term_xyz"),
        )
        result = run_sales_workflow(matched_inputs, mode="demo")
        self.assertIn("## Alert Keyword Matches", result.report)
        self.assertIn("`analytics`", result.report)

        unmatched_inputs = SalesInputs(
            product_name=base.product_name,
            company_url=base.company_url,
            product_category=base.product_category,
            competitors=base.competitors,
            value_proposition=base.value_proposition,
            target_customer=base.target_customer,
            product_doc_text=base.product_doc_text,
            alert_keywords=("nonexistent_term_xyz",),
        )
        unmatched_result = run_sales_workflow(unmatched_inputs, mode="demo")
        self.assertIn("## Alert Keyword Matches", unmatched_result.report)
        self.assertIn("No matches found", unmatched_result.report)

    def test_urls(self):
        for url in ["not a url", "ftp://example.com", "https://", "https://user:pw@example.com", "https://[broken", "https://example.com:abc"]:
            self.assertFalse(valid_url(url), url)
        self.assertTrue(valid_url("https://example.com/path"))

    def test_missing_input(self):
        with self.assertRaises(ValueError):
            SalesInputs.from_form(
                "", "https://example.com", "Analytics", "https://example.org", "Value", "Role")

    def test_bad_competitor(self):
        with self.assertRaises(ValueError):
            SalesInputs.from_form(
                "Product", "https://example.com", "Analytics", "bad", "Value", "Role")

    def test_message_text(self):
        self.assertEqual(message_text(SimpleNamespace(content=[
                         {"type": "reasoning", "text": "ignore"}, {"type": "text", "text": "report"}])), "report")

    def test_groq_config_default_and_override(self):
        from michael_kearns_capstone.config import get_model
        factory = Mock()
        dotenv = SimpleNamespace(load_dotenv=Mock())
        with patch.dict(sys.modules, {"langchain_groq": SimpleNamespace(ChatGroq=factory), "dotenv": dotenv}):
            with patch.dict(os.environ, {"GROQ_API_KEY": "test-placeholder"}, clear=True):
                get_model()
                factory.assert_called_once_with(
                    model="openai/gpt-oss-20b", timeout=90, max_retries=1)
                os.environ["GROQ_MODEL"] = "openai/gpt-oss-120b"
                get_model()
                self.assertEqual(
                    factory.call_args.kwargs["model"], "openai/gpt-oss-120b")
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaisesRegex(ValueError, "GROQ_API_KEY"):
                    get_model()

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            run_sales_workflow(example_inputs(), mode="other")

    @patch("michael_kearns_capstone.config.get_model")
    @patch("michael_kearns_capstone.agents.create_research_agent")
    @patch("michael_kearns_capstone.agents.create_competitor_agent")
    @patch("michael_kearns_capstone.agents.create_report_agent")
    def test_live_orchestration_mocked(
        self, report_factory, competitor_factory, research_factory, model_factory
    ):
        model_factory.return_value = SimpleNamespace(model_name="mock-groq")
        research_factory.return_value.invoke.return_value = {
            "messages": [
                SimpleNamespace(
                    type="tool", name="get_company_research", status="success"
                ),
                SimpleNamespace(content="research notes"),
            ]
        }
        competitor_factory.return_value.invoke.return_value = {
            "messages": [SimpleNamespace(content="competitor notes")]
        }
        report_factory.return_value.invoke.return_value = {
            "messages": [SimpleNamespace(content="sample report")]
        }
        result = run_sales_workflow(example_inputs(), mode="live")
        self.assertTrue(result.tool_called)
        self.assertIn("LIVE WEB RESEARCH BRIEF", result.report)
        self.assertIn("sample report", result.report)
        self.assertIn(
            "research_notes",
            report_factory.return_value.invoke.call_args.args[0]["messages"][0]["content"],
        )
        self.assertIn(
            "competitor notes",
            report_factory.return_value.invoke.call_args.args[0]["messages"][0]["content"],
        )
