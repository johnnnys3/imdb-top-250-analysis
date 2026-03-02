# IMDb Top 250 Movies Analysis

A comprehensive data analysis project that scrapes and analyzes IMDb's Top 250 movies, featuring web scraping, data visualization, and statistical analysis.

## Features

- **Web Scraping**: Automated extraction of movie data from IMDb's Top 250 chart
- **Data Analysis**: Statistical analysis of movie ratings, years, and trends
- **Visualization**: Interactive charts and graphs using matplotlib and seaborn
- **Robust Architecture**: Multiple extraction methods with fallback mechanisms
- **Clean Data Export**: Structured CSV output for further analysis

## Project Overview

This project demonstrates:
- Web scraping with BeautifulSoup and requests
- Data manipulation and analysis with pandas
- Statistical analysis and descriptive statistics
- Multiple chart types for data exploration
- Detailed logging and error reporting code architecture
- Data cleaning and preprocessing techniques

## Technologies Used

- **Python 3.8+**
- **BeautifulSoup4** - HTML parsing and web scraping
- **Requests** - HTTP library for web requests
- **Pandas** - Data manipulation and analysis
- **Matplotlib & Seaborn** - Data visualization
- **Jupyter Notebook** - Interactive analysis environment

## Project Structure

```
IMDB_analysis/
├── README.md                 # Project documentation
├── requirements.txt          # Python dependencies
├── .gitignore              # Git ignore file
├── imdb_scraper.py         # Web scraping module
├── IMDB_analysis.ipynb     # Data analysis notebook
├── imdb_top_250_movies.csv # Scraped dataset
├── tests/                  # Unit tests
│   └── test_scraper.py
└── data/                   # Data directory
    └── imdb_top_250_movies.csv
```

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd IMDB_analysis
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the scraper**
   ```bash
   python imdb_scraper.py
   ```

4. **Explore the analysis**
   ```bash
   jupyter notebook IMDB_analysis.ipynb
   ```

## Analysis Highlights

- **Rating Distribution**: Analysis of IMDb rating patterns
- **Temporal Trends**: Movie release trends across decades
- **Rank-Rating Correlation**: Statistical relationship between rankings and ratings
- **Decade Comparisons**: Rating distribution by time periods

## Testing

Run the test suite:
```bash
python -m pytest tests/
```

## Key Features Demonstrated

- **Robust Web Scraping**: Handles website structure changes with fallback methods
- **Data Cleaning**: Proper data type conversion and validation
- **Statistical Analysis**: Correlation analysis and descriptive statistics
- **Visualization**: Multiple chart types for data exploration
- **Error Handling**: Comprehensive exception handling throughout

## Configuration

The scraper includes:
- Custom user-agent headers to avoid blocking
- Multiple data extraction strategies
- Configurable output formats
- Detailed logging and error reporting

## Sample Insights

- Strong negative correlation (-0.95) between rank and rating
- 1990s represented most frequently in top 250
- Rating distribution clusters between 8.6-9.3
- Clear decade-based rating patterns

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

This project is for educational purposes. Please respect IMDb's terms of service when using the scraper.

## Project Goals

This project was designed to showcase:
- Full-stack data engineering skills
- Web scraping expertise
- Data analysis and visualization capabilities
- Clean, maintainable code architecture
- Professional project organization

---

**Note**: This project is for educational demonstration. Always respect website terms of service and robots.txt when scraping data.
