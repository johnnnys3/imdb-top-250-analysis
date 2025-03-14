import requests  # For making HTTP requests to the IMDb website
import json  # For parsing JSON data from the IMDb page
import pandas as pd  # For creating and manipulating dataframes, and saving to CSV
from bs4 import BeautifulSoup  # For parsing HTML and extracting data
import re  # For using regular expressions to extract specific patterns

# The URL for IMDb's Top 250 movies page
URL = "https://www.imdb.com/chart/top/"
# Headers to mimic a real browser request, helping avoid blocks from the website
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
}

def get_imdb_data(url, headers):
    """
    Make an HTTP request to the IMDb website and return the HTML content.
    
    Args:
        url (str): The URL to request
        headers (dict): Headers to include in the request
        
    Returns:
        str or None: The HTML content if successful, None otherwise
    """
    try:
        # Send HTTP GET request to the specified URL with headers
        response = requests.get(url, headers=headers)
        # Raise an exception if the request was unsuccessful (e.g., 404, 500)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        # Print the error and return None if any request-related exception occurs
        print(f"Request failed: {e}")
        return None
    # Return the HTML content of the page
    return response.text

def parse_imdb_data(html):
    """
    Extract JSON data embedded within the IMDb page.
    
    Args:
        html (str): The HTML content of the IMDb page
        
    Returns:
        dict or None: Parsed JSON data if found, None otherwise
    """
    # Create a BeautifulSoup object to parse the HTML
    soup = BeautifulSoup(html, "html.parser")
    # Find the script tag containing JSON data (IMDb stores structured data here)
    script_tag = soup.find("script", type="application/ld+json")
    if not script_tag:
        # If the script tag isn't found, IMDb may have changed their structure
        print("IMDb structure has changed again! No JSON data found.")
        return None
    # Parse the JSON string within the script tag and return it
    return json.loads(script_tag.string)

def extract_movie_data_directly(html):
    """
    Extract movie data directly from the HTML structure of the IMDb page.
    
    Args:
        html (str): The HTML content of the IMDb page
        
    Returns:
        list: A list of dictionaries containing movie data
    """
    # Create a BeautifulSoup object to parse the HTML
    soup = BeautifulSoup(html, "html.parser")
    # Initialize an empty list to store movie data
    movies_list = []
    
    # Find all movie containers in the current IMDb structure
    # Each movie is in a list item with this specific class
    movie_containers = soup.select('li.ipc-metadata-list-summary-item')
    
    if not movie_containers:
        # If no containers are found, the selector may be outdated
        print("Cannot find movie containers with the expected selector.")
        return []
    
    # Loop through each container to extract movie details
    for i, container in enumerate(movie_containers):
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
    
    # Return the complete list of movie data
    return movies_list

def save_to_csv(data, filename):
    """
    Save the movie data to a CSV file.
    
    Args:
        data (list): List of dictionaries containing movie data
        filename (str): Name of the CSV file to create
        
    Returns:
        pandas.DataFrame: The DataFrame created from the data
    """
    # Convert the list of dictionaries to a pandas DataFrame
    df = pd.DataFrame(data)
    # Save the DataFrame to a CSV file
    df.to_csv(filename, index=False, encoding="utf-8")
    # Return the DataFrame for potential further use
    return df

def main():
    """
    Main function to orchestrate the scraping process.
    """
    print("Fetching data from IMDb...")
    # Get the HTML content from the IMDb page
    html = get_imdb_data(URL, HEADERS)
    if html is None:
        # Exit if we couldn't get the HTML
        return
    
    print(f"Received HTML content: {len(html)} characters")
    
    # Try direct HTML scraping first (most reliable for current structure)
    print("Extracting movie data directly from HTML...")
    movies_list = extract_movie_data_directly(html)
    
    if not movies_list:
        # If direct extraction failed, try the JSON approach as a backup
        print("Direct extraction failed, trying JSON approach...")
        data = parse_imdb_data(html)
        if data is None:
            # If both methods fail, we can't proceed
            print("Both extraction methods failed. IMDb structure may have changed significantly.")
            return
        
        # Extract data from JSON with year parsing
        movies_list = []
        # Loop through each movie item in the JSON data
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
    

    # Save the data to CSV
    df = save_to_csv(movies_list, "imdb_top_250_movies.csv")
    print(f"✅ IMDb Scraper Completed!")
    print(f"📂 CSV file saved: imdb_top_250_movies.csv")
    print(f"🎬 Total Movies Extracted: {len(df)}")

# Standard Python idiom to ensure code runs only when executed directly (not imported)
if __name__ == "__main__":
    main()