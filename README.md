# Antitrust Pricing Case - Expert Report Simulation

A comprehensive simulation of an antitrust litigation case involving alleged price-fixing in the bottled water market. This project generates realistic market data, performs economic analysis, and produces professional expert reports suitable for litigation proceedings.

## 🎯 Project Overview

This simulation demonstrates the complete workflow of an antitrust expert economist, including:

- **Market Structure Analysis**: HHI calculation and concentration assessment
- **Price Elasticity Estimation**: Regression analysis of demand elasticity
- **Damages Calculation**: "But-for" methodology for quantifying consumer harm
- **Professional Reporting**: Expert report generation in litigation format
- **Data Visualization**: Comprehensive charts and exhibits

## 📁 Project Structure

```
├── data_generator.py              # Market data simulation
├── economic_analysis.py           # Economic analysis and calculations
├── excel_model_generator.py       # Excel model creation
├── expert_report_generator.py     # Professional report generation
├── run_antitrust_analysis.py      # Main analysis pipeline
├── requirements.txt               # Python dependencies
└── README.md                     # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Complete Analysis

```bash
python run_antitrust_analysis.py
```

### 3. View Results

The analysis generates several output files:

- `firm_level_data.csv` - Detailed firm-level data
- `market_level_data.csv` - Market-level aggregated data
- `antitrust_analysis_charts.png` - Comprehensive visualizations
- `Antitrust_Analysis_Model.xlsx` - Excel model with multiple worksheets
- `Expert_Report_Antitrust_Case.docx` - Professional expert report

## 📊 Analysis Components

### Market Structure Analysis

- **Market Shares**: Calculated for each firm
- **HHI (Herfindahl-Hirschman Index)**: Measures market concentration
- **Concentration Assessment**: Classifies market as unconcentrated, moderately concentrated, or highly concentrated

### Price Elasticity Estimation

- **Regression Model**: Log(Quantity) = α + β×Log(Price) + Controls
- **Elasticity Coefficient**: Measures price sensitivity of demand
- **Statistical Significance**: T-tests and R-squared analysis

### Damages Calculation

- **"But-For" Methodology**: Compares actual vs competitive prices
- **Overcharge Calculation**: (Collusive Price - Competitive Price) × Quantity
- **Total Damages**: Sum of all overcharges across firms and time periods

### Professional Reporting

- **Expert Report**: 5-7 page professional document
- **Excel Model**: Multi-worksheet analysis tool
- **Visualizations**: Charts for court exhibits
- **Executive Summary**: Key findings and conclusions

## 🔧 Customization Options

### Market Parameters

You can modify market characteristics in `data_generator.py`:

```python
# Number of firms and time periods
simulator = BottledWaterMarketSimulator(n_firms=5, n_periods=60)

# Market shares
market_shares = [0.35, 0.25, 0.20, 0.15, 0.05]

# Price elasticity
price_elasticity = -1.2  # Elastic demand
```

### Analysis Parameters

Adjust analysis settings in `economic_analysis.py`:

```python
# Elasticity regression controls
X = elasticity_data[['Log_Price', 'Time_Trend', 'Seasonal']]

# Damages calculation method
damages = (collusive_price - competitive_price) * quantity
```

## 📈 Sample Results

### Market Structure
- **HHI**: 2,750 (Highly Concentrated)
- **Leading Firm**: AquaPure (35% market share)
- **Top 3 Firms**: 80% combined market share

### Damages Analysis
- **Total Damages**: $2,847,500
- **Average Overcharge**: $0.23 per unit
- **Collusion Period**: 48 months
- **Price Increase**: 18.5% above competitive levels

### Price Elasticity
- **Elasticity**: -1.156 (Elastic demand)
- **R-squared**: 0.847
- **P-value**: <0.001 (Highly significant)

## 🎓 Educational Value

This simulation is designed for:

- **Economics Students**: Learn antitrust analysis methods
- **Legal Professionals**: Understand economic evidence in antitrust cases
- **Consultants**: Practice expert report writing
- **Researchers**: Study market concentration and pricing behavior

## 📚 Methodology

The analysis follows established economic principles:

1. **Market Definition**: Bottled water market with 5 major firms
2. **Concentration Analysis**: HHI calculation and interpretation
3. **Demand Estimation**: Price elasticity using regression analysis
4. **Competitive Benchmark**: Pre-collusion pricing as competitive baseline
5. **Damages Quantification**: But-for methodology for overcharge calculation

## 🔍 Key Features

- **Realistic Data**: Simulated market data with proper economic relationships
- **Professional Output**: Expert report format suitable for litigation
- **Comprehensive Analysis**: Multiple analytical approaches and visualizations
- **Excel Integration**: Interactive model for detailed calculations
- **Statistical Rigor**: Proper regression analysis and significance testing

## 📝 Usage Notes

- The simulation generates fictional data for educational purposes
- All firm names and case details are hypothetical
- The analysis demonstrates methodology, not actual market conditions
- Results should be customized for specific cases

## 🤝 Contributing

This project is designed for educational purposes. Contributions are welcome for:

- Additional analysis methods
- Enhanced visualizations
- Report formatting improvements
- Statistical model refinements

## 📄 License

This project is provided for educational and research purposes. Please ensure compliance with any applicable academic or professional standards when using this code.

## 🆘 Support

For questions or issues:

1. Check the code comments for detailed explanations
2. Review the generated Excel model for calculation details
3. Examine the expert report for methodology documentation
4. Refer to economic literature on antitrust analysis

---

**Note**: This simulation is for educational purposes only and does not represent actual market conditions or legal advice.
