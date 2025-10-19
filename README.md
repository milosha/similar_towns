# Similar Towns - EU LAU Population Visualization

An interactive visualization tool for exploring and comparing European Local Administrative Units (LAUs) by population size across 32 countries.

## Overview

This project processes EU LAU data from the 2024 dataset and provides an interactive beeswarm chart visualization that allows you to explore population distributions across different countries and administrative units.

## Features

### Data Processing
- **Excel to JSON pipeline**: Processes EU-27 LAU 2024 data from Excel format
- **Population bucketing**: Categorizes LAUs into size ranges
  - < 5,000
  - 5,000-9,999
  - 10,000 increments (up to 1M)
  - 100,000 increments (1M+)
- **Multilingual support**: Handles national and Latin name variations
- **City aggregation**: Automatically creates aggregate entries for metropolitan areas
- **Data filtering**: Exports only LAUs with population ≥ 5,000

### Interactive Visualization
- **Beeswarm chart**: D3.js-based visualization showing LAU distribution
- **Country selection**: Checkboxes to select which countries to display
- **Dynamic Y-axis**: Shows only population buckets with data
- **Responsive design**: Chart adapts to container width
- **Interactive tooltips**: Hover over dots to see LAU details
- **Wikipedia integration**: Click any LAU to search on Wikipedia

## Data

The project includes data for **13,625 LAUs** across **32 European countries**:

AT, BE, BG, CH, CY, CZ, DE, DK, EE, EL, ES, FI, FR, HR, HU, IE, IT, LI, LT, LU, LV, MK, MT, NL, NO, PL, PT, RO, SE, SI, SK, TR

### Dataset Columns
- `LAU NAME NATIONAL`: Name in the local language
- `LAU NAME LATIN`: Standardized Latin name
- `LAU NAME INT`: International name (if different from national)
- `POPULATION`: Population count
- `CITY NAME`: Parent city (for metropolitan areas)
- `COUNTRY`: Two-letter country code
- `BELONGS TO CITY`: Boolean indicating if LAU is part of a larger city
- `IS CITY`: Boolean indicating if this is a city aggregate row
- `BUCKET10K`: Population bucket label
- `BUCKET10KID`: Numeric bucket identifier for sorting

## Installation

### Prerequisites
- Python 3.12+
- pip
- Modern web browser

### Setup

1. Clone the repository:
```bash
git clone git@github.com:milosha/similar_towns.git
cd similar_towns
```

2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Processing the Data

Run the data processing script to generate the JSON file:

```bash
python data_processing.py
```

This will:
1. Load the Excel file from `data/EU-27-LAU-2024-NUTS-2024.xlsx`
2. Process all country sheets
3. Create derived columns (LAU NAME INT, BELONGS TO CITY, IS CITY, population buckets)
4. Filter data (population >= 5,000)
5. Export to `data/laus.json`

The script provides detailed progress information for each step.

### Viewing the Visualization

1. Start a local web server:
```bash
python -m http.server 8000
```

2. Open your browser to:
```
http://localhost:8000
```

3. Use the interface:
   - Check country boxes to select which to visualize
   - Use "Select All" / "Deselect All" for quick selection
   - Hover over dots to see LAU details
   - Click dots to search Wikipedia for that location

## Project Structure

```
similar_towns/
├── data/
│   ├── EU-27-LAU-2024-NUTS-2024.xlsx  # Source data
│   └── laus.json                       # Processed data
├── data_processing.py                  # Data pipeline
├── index.html                          # Visualization webapp
├── requirements.txt                    # Python dependencies
├── .gitignore                          # Git ignore rules
└── README.md                           # This file
```

## Technologies

- **Python**: Data processing
  - pandas: Data manipulation
  - openpyxl: Excel file reading
- **JavaScript**: Visualization
  - D3.js v7: Chart rendering and interactions
- **HTML/CSS**: User interface

## Data Source

EU LAU 2024 dataset aligned with NUTS 2024, published by Eurostat.

Source: [Eurostat - Local Administrative Units (LAU)](https://ec.europa.eu/eurostat/web/nuts/local-administrative-units)

The dataset includes detailed information on local administrative units across EU countries, including population data, geographic codes, and territorial relationships.

## License

This project is for educational and research purposes.

## Contributing

This is a personal project, but feel free to fork and adapt for your own use.

## Author

Created with assistance from Claude Code.
