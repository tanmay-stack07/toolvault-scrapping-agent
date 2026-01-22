import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
import sys
import os

# Add src to path
sys.path.append(os.getcwd())

from src.intel.processor import process_pending_urls

@pytest.mark.asyncio
async def test_process_pending_urls_no_pending():
    """Test when no pending URLs exist."""
    
    # Mock supabase client
    with patch("src.intel.processor.supabase") as mock_supabase:
        # Mock raw_tools response
        mock_raw_response = MagicMock()
        mock_raw_response.data = [
            {"url_hash": "hash1", "url": "http://example.com/1"},
            {"url_hash": "hash2", "url": "http://example.com/2"}
        ]
        
        # Mock page_intel response (all processed)
        mock_processed_response = MagicMock()
        mock_processed_response.data = [
            {"url_hash": "hash1"},
            {"url_hash": "hash2"}
        ]
        
        # Setup chain for table().select().execute()
        mock_supabase.table.return_value.select.return_value.execute.side_effect = [
            mock_raw_response,       # 1st call: raw_tools
            mock_processed_response  # 2nd call: page_intel
        ]
        
        # Run function
        await process_pending_urls()
        
        # Assertions
        assert mock_supabase.table.call_count == 2
        # Should not call BrowserEngine or insert anything new
        # We can't easily check BrowserEngine init unless we mock it too, 
        # but we can check no inserts happened.
        assert mock_supabase.table("page_intel").insert.called is False


@pytest.mark.asyncio
async def test_process_pending_urls_with_pending():
    """Test when pending URLs exist and are processed successfully."""
    
    with patch("src.intel.processor.supabase") as mock_supabase, \
         patch("src.intel.processor.BrowserEngine") as MockBrowserEngine, \
         patch("src.intel.processor.extract_semantic_content") as mock_extract:
        
        # 1. Mock Database
        # raw_tools has 2 items
        mock_raw_response = MagicMock()
        mock_raw_response.data = [
            {"url_hash": "hash1", "url": "http://example.com/1"}, # Already processed
            {"url_hash": "hash2", "url": "http://example.com/2"}  # Pending
        ]
        
        # page_intel has 1 item
        mock_processed_response = MagicMock()
        mock_processed_response.data = [
            {"url_hash": "hash1"}
        ]
        
        # Setup select returns
        mock_supabase.table.return_value.select.return_value.execute.side_effect = [
            mock_raw_response,
            mock_processed_response
        ]
        
        # 2. Mock Browser
        mock_engine = AsyncMock()
        MockBrowserEngine.return_value = mock_engine
        
        # fetch_page returns success
        mock_engine.fetch_page.return_value = {
            "status": "success",
            "html": "<html>...</html>",
            "title": "Example Title"
        }
        
        # 3. Mock Extractor
        mock_extract.return_value = {
            "title": "Example Title",
            "meta_desc": "Desc",
            "hero_text": "Hero"
        }
        
        # Run
        await process_pending_urls()
        
        # Assertions
        
        # Should start and stop engine
        mock_engine.start.assert_called_once()
        mock_engine.stop.assert_called_once()
        
        # Should fetch page for pending URL
        mock_engine.fetch_page.assert_called_with("http://example.com/2")
        
        # Should insert into page_intel
        # insert().execute() chain
        insert_mock = mock_supabase.table("page_intel").insert
        insert_mock.assert_called()
        
        # Verify data passed to insert
        args, _ = insert_mock.call_args
        inserted_data = args[0]
        assert inserted_data["url_hash"] == "hash2"
        assert inserted_data["status"] == "success"
        assert inserted_data["title"] == "Example Title"


@pytest.mark.asyncio
async def test_process_pending_urls_unsafe():
    """Test unsafe URL handling."""
    
    with patch("src.intel.processor.supabase") as mock_supabase, \
         patch("src.intel.processor.BrowserEngine") as MockBrowserEngine:
        
        # Mock engine async methods
        mock_engine = AsyncMock()
        MockBrowserEngine.return_value = mock_engine
        
        # 1. Mock Database
        mock_raw_response = MagicMock()
        mock_raw_response.data = [
            {"url_hash": "hash_unsafe", "url": "https://instagram.com/p/123"}
        ]
        mock_processed_response = MagicMock()
        mock_processed_response.data = []
        
        mock_supabase.table.return_value.select.return_value.execute.side_effect = [
            mock_raw_response,
            mock_processed_response
        ]
        
        # Run
        await process_pending_urls()
        
        # Assertions
        # Should insert 'unsafe' status
        insert_mock = mock_supabase.table("page_intel").insert
        args, _ = insert_mock.call_args
        inserted_data = args[0]
        assert inserted_data["url_hash"] == "hash_unsafe"
        assert inserted_data["status"] == "unsafe"
        
        # Browser engine should NOT be called to fetch this URL
        mock_engine.fetch_page.assert_not_called()
