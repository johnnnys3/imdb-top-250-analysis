# IMDb Top 250 Movies Analysis

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter&logoColor=white)
![License](https://img.shields.io/badge/license-unspecified-lightgrey)

A Python data analysis project that collects, cleans, and explores IMDb Top 250 movie data. The project combines web scraping, structured data export, exploratory analysis, and visualization to uncover trends in ratings, release years, rankings, and movie distribution across decades.

## Overview

This project demonstrates a complete data workflow: extracting data from the web, preparing it for analysis, saving it as a reusable dataset, and generating insights through Python notebooks and visualizations.

## Features

- IMDb Top 250 movie data scraping
- Multiple extraction strategies for more robust scraping
- Data cleaning and validation
- CSV export for reusable analysis
- Rating and ranking analysis
- Decade-based trend exploration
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

## Project Structure

```text
IMDB_analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── imdb_scraper.py
├── IMDB_analysis.ipynb
├── imdb_top_250_movies.csv
├── tests/
│   └── test_scraper.py
└── data/
    └── imdb_top_250_movies.csv
```

## Getting Started

### Installation

```bash
git clone https://github.com/johnnnys3/IMDB_analysis.git
cd IMDB_analysis
pip install -r requirements.txt
```

### Run the Scraper

```bash
python imdb_scraper.py
```

### Explore the Analysis

```bash
jupyter notebook IMDB_analysis.ipynb
```

### Run Tests

```bash
python -m pytest tests/
```

## Analysis Areas

- Rating distribution across the Top 250 list
- Relationship between ranking and rating
- Movie release trends by decade
- Frequency of highly rated movies across time periods
- Patterns in the composition of IMDb's top-ranked films

## Portfolio Value

This project demonstrates Python scripting, web scraping, data cleaning, exploratory data analysis, visualization, file export, and project organization. It is useful as a compact portfolio project for data analysis and data engineering fundamentals.

## Responsible Scraping Note

This project is for educational use. Always respect website terms of service, robots.txt rules, and responsible scraping practices.

## Contact

**John Kessie**  
GitHub: [johnnnys3](https://github.com/johnnnys3)  
Email: johnkessie04@gmail.com

## License

No license specified.
