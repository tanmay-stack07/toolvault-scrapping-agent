import pytest
from unittest.mock import patch, AsyncMock, MagicMock
import httpx
from src.classify import llm_client

@pytest.mark.asyncio
async def test_call_qwen_success():
    # Mock response data
    mock_response_data = {
        "choices": [
            {
                "message": {
                    "content": "{\"tool_name\": \"Test Tool\"}"
                }
            }
        ]
    }

    # Setup mocks
    with patch("src.classify.llm_client.FIREWORKS_API_KEY", "fake_key"):
        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            # Configure mock response
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_response.raise_for_status.return_value = None
            mock_post.return_value = mock_response

            # Call function
            result = await llm_client.call_qwen("test prompt")

            # Verify
            assert result == "{\"tool_name\": \"Test Tool\"}"
            mock_post.assert_called_once()
            
            # Check args
            args, kwargs = mock_post.call_args
            assert kwargs["json"]["messages"][0]["content"] == "test prompt"
            assert kwargs["headers"]["Authorization"] == "Bearer fake_key"

@pytest.mark.asyncio
async def test_call_qwen_missing_api_key():
    # Patch the global variable to be None
    with patch("src.classify.llm_client.FIREWORKS_API_KEY", None):
        with pytest.raises(ValueError, match="FIREWORKS_API_KEY environment variable is not set"):
            await llm_client.call_qwen("test prompt")

@pytest.mark.asyncio
async def test_call_qwen_http_error():
    with patch("src.classify.llm_client.FIREWORKS_API_KEY", "fake_key"):
        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            # Configure mock to raise error
            mock_response = MagicMock()
            mock_response.status_code = 500
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "Internal Server Error", request=MagicMock(), response=mock_response
            )
            mock_post.return_value = mock_response

            # Verify exception
            with pytest.raises(httpx.HTTPStatusError):
                await llm_client.call_qwen("test prompt")
