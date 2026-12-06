import os
import unittest
from unittest.mock import Mock, patch

from fastapi import HTTPException

from app import QuestionRequest, ask_homework, health


class HomeworkHelperTests(unittest.TestCase):
    def test_health_reports_missing_key_without_exposing_it(self):
        with patch.dict(os.environ, {}, clear=True):
            result = health()
        self.assertEqual(result["status"], "running")
        self.assertFalse(result["gemini_configured"])
        self.assertNotIn("api_key", result)

    def test_question_requires_a_configured_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                ask_homework(QuestionRequest(question="Explain fractions"))
        self.assertEqual(caught.exception.status_code, 503)

    @patch("app.requests.post")
    def test_successful_gemini_response_is_returned(self, post):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            "candidates": [{
                "content": {
                    "parts": [{"text": "A fraction is part of a whole."}]
                }
            }]
        }
        post.return_value = response

        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}, clear=True):
            result = ask_homework(QuestionRequest(question="What is a fraction?"))

        self.assertEqual(result["answer"], "A fraction is part of a whole.")
        self.assertTrue(post.called)
        self.assertEqual(post.call_args.kwargs["timeout"], (10, 60))

    @patch("app.requests.post")
    def test_provider_rate_limit_returns_helpful_error(self, post):
        response = Mock()
        response.status_code = 429
        post.return_value = response

        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                ask_homework(QuestionRequest(question="Help me with maths"))

        self.assertEqual(caught.exception.status_code, 502)
        self.assertIn("usage limit", caught.exception.detail)

    @patch("app.requests.post")
    def test_empty_provider_response_is_handled(self, post):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {"candidates": []}
        post.return_value = response

        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                ask_homework(QuestionRequest(question="Explain photosynthesis"))

        self.assertEqual(caught.exception.status_code, 502)


if __name__ == "__main__":
    unittest.main()
