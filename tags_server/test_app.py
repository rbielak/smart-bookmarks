import os
import unittest
from unittest.mock import patch, MagicMock
from app import app, tags_from_text, call_llm, call_llm_openai, make_list

class TestApp(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    @patch('app.call_llm')
    @patch('app.call_llm_openai')
    def test_tags_from_text_uses_call_llm_by_default(self, mock_openai, mock_llm):
        if "USE_OPENAI" in os.environ:
            del os.environ["USE_OPENAI"]
        
        html = "<html><head><title>Test Page</title></head><body>Hello World</body></html>"
        tags, title = tags_from_text(html)
        
        self.assertEqual(title, "Test Page")
        mock_llm.assert_called_once()
        mock_openai.assert_not_called()

    @patch('app.call_llm')
    @patch('app.call_llm_openai')
    def test_tags_from_text_uses_openai_when_env_set(self, mock_openai, mock_llm):
        os.environ["USE_OPENAI"] = "true"
        try:
            html = "<html><head><title>Test Page</title></head><body>Hello World</body></html>"
            tags, title = tags_from_text(html)
            
            self.assertEqual(title, "Test Page")
            mock_llm.assert_not_called()
            mock_openai.assert_called_once()
        finally:
            del os.environ["USE_OPENAI"]

    @patch('openai.OpenAI')
    def test_call_llm_openai_success(self, mock_openai_class):
        # Mocking OpenAI client and response
        mock_client = MagicMock()
        mock_openai_class.return_value = mock_client
        
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content='["tag1", "tag2", "tag3"]'))
        ]
        mock_client.chat.completions.create.return_value = mock_response

        all_tags = set()
        call_llm_openai(all_tags, "Some text content")
        
        # Verify result contains the clean, stripped and split tags
        # Note: make_list behaves like: clean_param.split(",")
        # so for ["tag1", "tag2", "tag3"], clean_param becomes: tag1, tag2, tag3
        # result: ['tag1', ' tag2', ' tag3']
        # let's clean any whitespace to verify
        cleaned_tags = {t.strip() for t in all_tags}
        self.assertEqual(cleaned_tags, {"tag1", "tag2", "tag3"})

    @patch('openai.OpenAI')
    def test_call_llm_openai_channel_parsing(self, mock_openai_class):
        # Mocking OpenAI client and response with <channel|> split format
        mock_client = MagicMock()
        mock_openai_class.return_value = mock_client
        
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content='ignored content <channel|> ["channel_tag1", "channel_tag2"]'))
        ]
        mock_client.chat.completions.create.return_value = mock_response

        all_tags = set()
        call_llm_openai(all_tags, "Some text content")
        
        cleaned_tags = {t.strip() for t in all_tags}
        self.assertEqual(cleaned_tags, {"channel_tag1", "channel_tag2"})

if __name__ == '__main__':
    unittest.main()
