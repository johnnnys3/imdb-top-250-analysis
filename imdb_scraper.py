import requests  # For making HTTP requests to the IMDb website
import json  # For parsing JSON data from the IMDb page
import pandas as pd  # For creating and manipulating dataframes, and saving to CSV
from bs4 import BeautifulSoup  # For parsing HTML and extracting data
import re  # For using regular expressions to extract specific patterns
import os  # For file path operations
import sys  # For returning a non-zero exit status on failure
import logging  # For logging operations and error tracking
from typing import List, Dict, Optional, Union  # For type hints

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# The URL for IMDb's Top 250 movies page
URL = "https://www.imdb.com/chart/top/"
# Headers to mimic a real browser request, helping avoid blocks from the website
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
}

def get_imdb_data(url: str, headers: Dict[str, str]) -> Optional[str]:
    """
    Make an HTTP request to the IMDb website and return the HTML content.
    
    Args:
        url (str): The URL to request
        headers (dict): Headers to include in the request
        
    Returns:
        str or None: The HTML content if successful, None otherwise
    """
    try:
        logger.info(f"Making request to {url}")
        # Send HTTP GET request to the specified URL with headers
        response = requests.get(url, headers=headers, timeout=30)
        # Raise an exception if the request was unsuccessful (e.g., 404, 500)
        response.raise_for_status()
        logger.info(f"Successfully retrieved {len(response.text)} characters")
    except requests.exceptions.Timeout as e:
        logger.error(f"Request timed out: {e}")
        return None
    except requests.exceptions.ConnectionError as e:
        logger.error(f"Connection error: {e}")
        return None
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error occurred: {e}")
        return None
    except requests.exceptions.RequestException as e:
        # Print the error and return None if any request-related exception occurs
        logger.error(f"Request failed: {e}")
        return None
    except Exception as e:
        # Last-resort guard so an unexpected error never crashes the scraper
        logger.error(f"Unexpected error while fetching {url}: {e}")
        return None
    # Return the HTML content of the page
    return response.text

def parse_imdb_data(html: str) -> Optional[Dict]:
    """
    Extract JSON data embedded within the IMDb page.
    
    Args:
        html (str): The HTML content of the IMDb page
        
    Returns:
        dict or None: Parsed JSON data if found, None otherwise
    """
    try:
        # Create a BeautifulSoup object to parse the HTML
        soup = BeautifulSoup(html, "html.parser")
        # Find the script tag containing JSON data (IMDb stores structured data here)
        script_tag = soup.find("script", type="application/ld+json")
        if not script_tag:
            # If the script tag isn't found, IMDb may have changed their structure
            logger.warning("IMDb structure has changed again! No JSON data found.")
            return None
        # Parse the JSON string within the script tag and return it
        return json.loads(script_tag.string)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON data: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error parsing IMDb data: {e}")
        return None

def extract_movie_data_directly(html: str) -> List[Dict[str, Union[str, int]]]:
    """
    Extract movie data directly from the HTML structure of the IMDb page.
    
    Args:
        html (str): The HTML content of the IMDb page
        
    Returns:
        list: A list of dictionaries containing movie data
    """
    try:
        # Create a BeautifulSoup object to parse the HTML
        soup = BeautifulSoup(html, "html.parser")
        # Initialize an empty list to store movie data
        movies_list = []
        
        # Find all movie containers in the current IMDb structure
        # Each movie is in a list item with this specific class
        movie_containers = soup.select('li.ipc-metadata-list-summary-item')
        
        if not movie_containers:
            # If no containers are found, the selector may be outdated
            logger.warning("Cannot find movie containers with the expected selector.")
            return []
    
        # Loop through each container to extract movie details
        for i, container in enumerate(movie_containers):
            try:
                # Extract title - look for the title link wrapper element
                title_elem = container.select_one('.ipc-title-link-wrapper')
                # Get the text content or use "N/A" if element not found
                title = title_elem.get_text().strip() if title_elem else "N/A"
                
                # Extract year from the metadata items
                year = "N/A"
                # Find all metadata items (year, duration, rating)
                meta_items = container.select('.cli-title-metadata-item')
                # The first metadata item is typically the year
                if meta_items and len(meta_items) > 0:
                    year_text = meta_items[0].get_text().strip()
                    # Check if the text is a 4-digit year
                    if year_text.isdigit():
                        year = year_text
                
                # Extract rating - find the IMDb rating star element
                rating_elem = container.select_one('.ipc-rating-star--imdb')
                rating = "N/A"
                if rating_elem:
                    # Get the text and extract just the numeric rating using regex
                    rating_text = rating_elem.get_text().strip()
                    rating_match = re.search(r'(\d+\.\d+)', rating_text)
                    if rating_match:
                        rating = rating_match.group(1)
                
                # Extract URL from the title element's href attribute
                url = "N/A"
                if title_elem and title_elem.has_attr('href'):
                    # Construct the full URL by combining the base IMDb URL with the href
                    url = f"https://www.imdb.com{title_elem['href']}"
                
                # Add this movie's data to our list
                movies_list.append({
                    "rank": i + 1,  # Rank is simply the position in the list (0-indexed, so add 1)
                    "title": title,
                    "year": year,
                    "rating": rating,
                    "url": url
                })
            except Exception as e:
                logger.warning(f"Error extracting data for movie {i+1}: {e}")
                continue
    
        logger.info(f"Successfully extracted {len(movies_list)} movies using direct HTML parsing")
        # Return the complete list of movie data
        return movies_list
    except Exception as e:
        logger.error(f"Unexpected error in direct HTML extraction: {e}")
        return []

def save_to_csv(data: List[Dict[str, Union[str, int]]], filename: str) -> Optional[pd.DataFrame]:
    """
    Save the movie data to a CSV file.
    
    Args:
        data (list): List of dictionaries containing movie data
        filename (str): Name of the CSV file to create
        
    Returns:
        pandas.DataFrame: The DataFrame created from the data
    """
    try:
        # Create data directory if it doesn't exist
        directory = os.path.dirname(filename)
        if directory:
            os.makedirs(directory, exist_ok=True)
        
        # Convert the list of dictionaries to a pandas DataFrame
        df = pd.DataFrame(data)
        
        # Data validation
        if df.empty:
            logger.warning("No data to save")
            return None
        
        # Save the DataFrame to a CSV file
        df.to_csv(filename, index=False, encoding="utf-8")
        logger.info(f"Data saved to {filename}")
        
        # Return the DataFrame for potential further use
        return df
    except Exception as e:
        logger.error(f"Error saving data to CSV: {e}")
        return None

def main() -> int:
    """
    Main function to orchestrate the scraping process.

    Returns 0 on success and 1 on any failure so callers (and the shell)
    can tell a failed scrape from a successful one.
    """
    logger.info("Starting IMDb scraper...")
    
    # Get the HTML content from the IMDb page
    html = get_imdb_data(URL, HEADERS)
    if html is None:
        # Exit if we couldn't get the HTML
        logger.error("Failed to retrieve HTML content. Exiting.")
        return 1
    
    logger.info(f"Received HTML content: {len(html)} characters")
    
    # Try direct HTML scraping first (most reliable for current structure)
    logger.info("Extracting movie data directly from HTML...")
    movies_list = extract_movie_data_directly(html)
    
    if not movies_list:
        # If direct extraction failed, try the JSON approach as a backup
        logger.warning("Direct extraction failed, trying JSON approach...")
        data = parse_imdb_data(html)
        if data is None:
            # If both methods fail, we can't proceed
            logger.error("Both extraction methods failed. IMDb structure may have changed significantly.")
            return 1
        
        # Extract data from JSON with year parsing
        movies_list = []
        # Loop through each movie item in the JSON data
        try:
            for i, item in enumerate(data.get("itemListElement", [])):
                movie = item.get("item", {})
                rank = item.get("position", i + 1)
                
                # Try to extract year from datePublished field
                year = "N/A"
                if "datePublished" in movie:
                    # Use regex to extract just the year (first 4 digits)
                    date_match = re.search(r'^(\d{4})', movie.get("datePublished", ""))
                    if date_match:
                        year = date_match.group(1)
                
                # Add this movie's data to our list
                movies_list.append({
                    "rank": rank,
                    "title": movie.get("name", "N/A"),
                    "year": year,
                    "rating": movie.get("aggregateRating", {}).get("ratingValue", "N/A"),
                    "url": movie.get("url", "N/A")
                })
        except Exception as e:
            logger.error(f"Error processing JSON data: {e}")
            return 1

    # Save the data to CSV
    output_file = "data/imdb_top_250_movies.csv"
    df = save_to_csv(movies_list, output_file)
    
    if df is not None:
        logger.info("IMDb Scraper Completed Successfully!")
        logger.info(f"CSV file saved: {output_file}")
        logger.info(f"Total Movies Extracted: {len(df)}")
        
        # Display summary statistics
        if not df.empty and 'rating' in df.columns:
            try:
                # Convert rating to numeric for statistics
                df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
                avg_rating = df['rating'].mean()
                logger.info(f"Average Rating: {avg_rating:.2f}")
            except Exception as e:
                logger.warning(f"Could not calculate rating statistics: {e}")
    else:
        logger.error("Failed to save data")
        return 1

    return 0

# Standard Python idiom to ensure code runs only when executed directly (not imported)
if __name__ == "__main__":
    sys.exit(main())