"""
Unit tests for the IMDb scraper module.
"""

import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
import os
import sys

# Add the parent directory to the path to import the scraper module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from imdb_scraper import (
    get_imdb_data,
    parse_imdb_data,
    extract_movie_data_directly,
    save_to_csv,
    main
)


class TestIMDbScraper(unittest.TestCase):
    """Test cases for the IMDb scraper functions."""

    def setUp(self):
        """Set up test fixtures."""
        self.sample_html = """
        <html>
            <body>
                <ul class="ipc-metadata-list-summary-item">
                    <li class="ipc-metadata-list-summary-item">
                        <a class="ipc-title-link-wrapper" href="/title/tt0111161/">
                            <span>1. The Shawshank Redemption</span>
                        </a>
                        <span class="cli-title-metadata-item">1994</span>
                        <span class="ipc-rating-star--imdb">9.3</span>
                    </li>
                    <li class="ipc-metadata-list-summary-item">
                        <a class="ipc-title-link-wrapper" href="/title/tt0068646/">
                            <span>2. The Godfather</span>
                        </a>
                        <span class="cli-title-metadata-item">1972</span>
                        <span class="ipc-rating-star--imdb">9.2</span>
                    </li>
                </ul>
            </body>
        </html>
        """
        
        self.sample_json_html = """
        <html>
            <body>
                <script type="application/ld+json">
                {
                    "itemListElement": [
                        {
                            "position": 1,
                            "item": {
                                "name": "The Shawshank Redemption",
                                "datePublished": "1994-09-23",
                                "aggregateRating": {"ratingValue": "9.3"},
                                "url": "https://www.imdb.com/title/tt0111161/"
                            }
                        }
                    ]
                }
                </script>
            </body>
        </html>
        """

    @patch('imdb_scraper.requests.get')
    def test_get_imdb_data_success(self, mock_get):
        """Test successful HTTP request to IMDb."""
        mock_response = MagicMock()
        mock_response.text = "Sample HTML content"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = get_imdb_data("https://example.com", {"User-Agent": "test"})
        
        self.assertEqual(result, "Sample HTML content")
        mock_get.assert_called_once_with(
            "https://example.com",
            headers={"User-Agent": "test"},
            timeout=30
        )

    @patch('imdb_scraper.requests.get')
    def test_get_imdb_data_failure(self, mock_get):
        """Test HTTP request failure handling."""
        mock_get.side_effect = Exception("Connection error")
        
        result = get_imdb_data("https://example.com", {"User-Agent": "test"})
        
        self.assertIsNone(result)

    def test_parse_imdb_data_success(self):
        """Test successful JSON data parsing."""
        result = parse_imdb_data(self.sample_json_html)
        
        self.assertIsNotNone(result)
        self.assertIn("itemListElement", result)
        self.assertEqual(len(result["itemListElement"]), 1)

    def test_parse_imdb_data_no_script(self):
        """Test parsing when no JSON script is found."""
        html_without_script = "<html><body>No script here</body></html>"
        
        result = parse_imdb_data(html_without_script)
        
        self.assertIsNone(result)

    def test_extract_movie_data_directly_success(self):
        """Test successful movie data extraction from HTML."""
        result = extract_movie_data_directly(self.sample_html)
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["title"], "1. The Shawshank Redemption")
        self.assertEqual(result[0]["year"], "1994")
        self.assertEqual(result[0]["rating"], "9.3")
        self.assertEqual(result[0]["rank"], 1)

    def test_extract_movie_data_directly_no_containers(self):
        """Test extraction when no movie containers are found."""
        empty_html = "<html><body>No movies here</body></html>"
        
        result = extract_movie_data_directly(empty_html)
        
        self.assertEqual(result, [])

    def test_save_to_csv_success(self):
        """Test successful CSV file creation."""
        test_data = [
            {"rank": 1, "title": "Test Movie", "year": "2023", "rating": "8.5", "url": "test.com"}
        ]
        test_file = "test_output.csv"
        
        # Ensure the test file doesn't exist
        if os.path.exists(test_file):
            os.remove(test_file)
        
        result = save_to_csv(test_data, test_file)
        
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists(test_file))
        self.assertEqual(len(result), 1)
        
        # Clean up
        if os.path.exists(test_file):
            os.remove(test_file)

    def test_save_to_csv_empty_data(self):
        """Test CSV saving with empty data."""
        result = save_to_csv([], "test_empty.csv")
        
        self.assertIsNone(result)

    def test_save_to_csv_creates_directory(self):
        """Test that save_to_csv creates directories if they don't exist."""
        test_data = [{"rank": 1, "title": "Test"}]
        test_file = "test_dir/test_output.csv"
        
        # Ensure the directory doesn't exist
        if os.path.exists("test_dir"):
            os.rmdir("test_dir")
        
        result = save_to_csv(test_data, test_file)
        
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists("test_dir"))
        self.assertTrue(os.path.exists(test_file))
        
        # Clean up
        if os.path.exists(test_file):
            os.remove(test_file)
        if os.path.exists("test_dir"):
            os.rmdir("test_dir")


class TestDataValidation(unittest.TestCase):
    """Test cases for data validation and edge cases."""

    def test_extract_movie_data_with_missing_elements(self):
        """Test extraction when some HTML elements are missing."""
        incomplete_html = """
        <html>
            <body>
                <ul>
                    <li class="ipc-metadata-list-summary-item">
                        <a class="ipc-title-link-wrapper" href="/title/tt0111161/">
                            <span>1. The Shawshank Redemption</span>
                        </a>
                        <!-- Missing year and rating elements -->
                    </li>
                </ul>
            </body>
        </html>
        """
        
        result = extract_movie_data_directly(incomplete_html)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "1. The Shawshank Redemption")
        self.assertEqual(result[0]["year"], "N/A")
        self.assertEqual(result[0]["rating"], "N/A")

    def test_extract_movie_data_with_invalid_year(self):
        """Test extraction when year data is invalid."""
        invalid_year_html = """
        <html>
            <body>
                <ul>
                    <li class="ipc-metadata-list-summary-item">
                        <a class="ipc-title-link-wrapper" href="/title/tt0111161/">
                            <span>1. The Shawshank Redemption</span>
                        </a>
                        <span class="cli-title-metadata-item">NotAYear</span>
                        <span class="ipc-rating-star--imdb">9.3</span>
                    </li>
                </ul>
            </body>
        </html>
        """
        
        result = extract_movie_data_directly(invalid_year_html)
        
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["year"], "N/A")  # Should fall back to "N/A"


class TestMainExitCode(unittest.TestCase):
    """main() must report failure so a failed scrape is not mistaken for success."""

    @patch("imdb_scraper.get_imdb_data", return_value=None)
    def test_main_returns_1_when_html_cannot_be_fetched(self, _mock_fetch):
        self.assertEqual(main(), 1)

    @patch("imdb_scraper.save_to_csv", return_value=None)
    @patch("imdb_scraper.extract_movie_data_directly",
           return_value=[{"rank": 1, "title": "T", "year": "1994", "rating": "9.3", "url": "u"}])
    @patch("imdb_scraper.get_imdb_data", return_value="<html></html>")
    def test_main_returns_1_when_saving_fails(self, _fetch, _extract, _save):
        self.assertEqual(main(), 1)

    @patch("imdb_scraper.save_to_csv", return_value=pd.DataFrame({"rating": [9.3]}))
    @patch("imdb_scraper.extract_movie_data_directly",
           return_value=[{"rank": 1, "title": "T", "year": "1994", "rating": "9.3", "url": "u"}])
    @patch("imdb_scraper.get_imdb_data", return_value="<html></html>")
    def test_main_returns_0_on_success(self, _fetch, _extract, _save):
        self.assertEqual(main(), 0)


if __name__ == "__main__":
    unittest.main()
