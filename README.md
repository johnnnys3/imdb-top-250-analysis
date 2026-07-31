# IMDb Top 250 Movies Analysis

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter&logoColor=white)
![License](https://img.shields.io/badge/license-unspecified-lightgrey)

A Python data analysis project that collects, cleans, and explores IMDb Top 250 movie data. The project combines web scraping, structured data export, exploratory analysis, and visualization to uncover trends in ratings, release years, rankings, and movie distribution across decades. For educational use only — always respect a site's terms of service and `robots.txt` before scraping.

## Features

- IMDb Top 250 movie data scraping with multiple extraction strategies for robustness
- Data cleaning, validation, and CSV export for reusable analysis
- Rating and ranking analysis across decades
- Visualization with Matplotlib and Seaborn
- Logging and error handling in the scraper
- Basic test structure for scraper validation

## Tech Stack

- Python 3.8+
- BeautifulSoup4
- Requests
- Pandas
- Matplotlib
- Seaborn
- Jupyter Notebook
- Pytest

## Installation

```bash
git clone https://github.com/johnnnys3/IMDB_analysis.git
cd IMDB_analysis
pip install -r requirements.txt
```

## Usage

```bash
python imdb_scraper.py                # Run the scraper
jupyter notebook IMDB_analysis.ipynb  # Explore the analysis
python -m pytest tests/               # Run tests
```

## Project Structure

```text
IMDB_analysis/
├── README.md
├── requirements.txt
├── imdb_scraper.py
├── IMDB_analysis.ipynb
├── tests/
│   └── test_scraper.py
└── data/
    └── imdb_top_250_movies.csv
```

## Contributing

Contributions are welcome. Fork the repository, create a feature branch, and open a pull request describing your changes.

## License

No license specified.
