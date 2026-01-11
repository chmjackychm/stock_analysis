# Stock Analysis Dashboard

A Streamlit-based stock analysis tool that provides a Yahoo Finance-style interface for Chinese A-shares and HK stocks.

## Features

- **Real-time Quote**: Displays current price, change, and market status.
- **Interactive Charts**: Historical price trends (1-year) and fund flow analysis.
- **Key Metrics**: Market cap, PE ratio, PB ratio, and turnover rate.
- **Financial Summary**: Recent financial performance indicators.
- **Offline Report**: Generate downloadable HTML reports for offline viewing.
- **Excel Export**: Download all analysis data in a formatted Excel file.

## Installation

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd stock_analysis
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

2. Open your browser at `http://localhost:8501`.

3. Enter a stock code (e.g., `688347` for A-share or `00700` for HK stock) to view the analysis.

## Offline Report Generation

You can also generate a standalone HTML report via command line:

```bash
python generate_report.py
```
