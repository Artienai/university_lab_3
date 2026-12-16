import unittest
from unittest.mock import Mock, patch

import requests

from domain.errors import TranslationProviderError
from infrastructure.mymemory_client import MyMemoryClient


class MyMemoryClientTests(unittest.TestCase):
    @patch("infrastructure.mymemory_client.requests.get")
    def test_successful_response(self, get):
        response = Mock()
        response.json.return_value = {
            "responseStatus": 200,
            "responseData": {"translatedText": "Hello"},
        }
        get.return_value = response
        self.assertEqual(MyMemoryClient().translate("привет", "ru", "en"), "Hello")
        get.assert_called_once()

    @patch("infrastructure.mymemory_client.requests.get")
    def test_html_entities_are_decoded(self, get):
        response = Mock()
        response.json.return_value = {
            "responseStatus": 200,
            "responseData": {"translatedText": "Tom &amp; Jerry"},
        }
        get.return_value = response
        self.assertEqual(MyMemoryClient().translate("мультфильм", "ru", "en"), "Tom & Jerry")

    def test_empty_input_is_rejected_before_request(self):
        with self.assertRaises(TranslationProviderError):
            MyMemoryClient().translate("  ", "en", "ru")

    def test_oversized_input_is_rejected(self):
        with self.assertRaises(TranslationProviderError):
            MyMemoryClient().translate("я" * 251, "ru", "en")

    @patch("infrastructure.mymemory_client.requests.get")
    def test_http_error_is_converted(self, get):
        get.side_effect = requests.ConnectionError("offline")
        with self.assertRaises(TranslationProviderError):
            MyMemoryClient().translate("hello", "en", "ru")

    @patch("infrastructure.mymemory_client.requests.get")
    def test_api_error_is_converted(self, get):
        response = Mock()
        response.json.return_value = {
            "responseStatus": 403,
            "responseDetails": "Quota exceeded",
        }
        get.return_value = response
        with self.assertRaises(TranslationProviderError):
            MyMemoryClient().translate("hello", "en", "ru")


if __name__ == "__main__":
    unittest.main()
