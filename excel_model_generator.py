"""
Antitrust Pricing Case - Excel Model Generator
Creates comprehensive Excel workbook with market analysis, elasticity, and damages calculations
"""

import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import PieChart, LineChart, BarChart, Reference
from openpyxl.chart.axis import DateAxis
from openpyxl.utils.dataframe import dataframe_to_rows
import warnings
warnings.filterwarnings('ignore')

class ExcelModelGenerator:
    def __init__(self, firm_data_path='firm_level_data.csv', market_data_path='market_level_data.csv'):
        self.firm_data = pd.read_csv(firm_data_path)
        self.market_data = pd.read_csv(market_data_path)
        self.firm_data['Date'] = pd.to_datetime(self.firm_data['Date'])
        self.market_data['Date'] = pd.to_datetime(self.market_data['Date'])
        
    def create_excel_model(self, filename='Antitrust_Analysis_Model.xlsx'):
        """Create comprehensive Excel model with multiple worksheets"""
        
        wb = Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Create worksheets
        self.create_market_structure_sheet(wb)
        self.create_elasticity_sheet(wb)
        self.create_damages_sheet(wb)
        self.create_summary_sheet(wb)
        self.create_data_sheet(wb)
        
        # Save workbook
        wb.save(filename)
        print(f"Excel model saved as '{filename}'")
        
        return wb
    
    def create_market_structure_sheet(self, wb):
        """Create market structure and HHI analysis sheet"""
        
        ws = wb.create_sheet("Market Structure & HHI")
        
        # Headers
        headers = [
            "ANTITRUST CASE: BOTTLED WATER MARKET ANALYSIS",
            "Market Structure and Concentration Analysis",
            "",
            "Firm", "Market Share", "Market Share %", "HHI Contribution", "Cumulative HHI"
        ]
        
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=i, column=1, value=header)
            if i <= 2:
                cell.font = Font(bold=True, size=14 if i == 1 else 12)
            elif i == 4:
                cell.font = Font(bold=True)
        
        # Calculate market shares and HHI
        market_shares = self.firm_data.groupby('Firm')['Market_Share'].first().sort_values(ascending=False)
        hhi_contributions = market_shares ** 2 * 10000
        cumulative_hhi = hhi_contributions.cumsum()
        
        # Data rows
        row = 5
        for firm, share in market_shares.items():
            ws.cell(row=row, column=1, value=firm)
            ws.cell(row=row, column=2, value=round(share, 4))
            ws.cell(row=row, column=3, value=f"{share:.1%}")
            ws.cell(row=row, column=4, value=round(hhi_contributions[firm], 0))
            ws.cell(row=row, column=5, value=round(cumulative_hhi[firm], 0))
            row += 1
        
        # Total HHI
        total_hhi = hhi_contributions.sum()
        ws.cell(row=row, column=1, value="TOTAL HHI")
        ws.cell(row=row, column=4, value=round(total_hhi, 0))
        ws.cell(row=row, column=1).font = Font(bold=True)
        ws.cell(row=row, column=4).font = Font(bold=True)
        
        # Market concentration interpretation
        row += 2
        ws.cell(row=row, column=1, value="MARKET CONCENTRATION ASSESSMENT")
        ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        
        row += 1
        if total_hhi < 1500:
            concentration = "Unconcentrated"
        elif total_hhi < 2500:
            concentration = "Moderately Concentrated"
        else:
            concentration = "Highly Concentrated"
        
        ws.cell(row=row, column=1, value=f"HHI Level: {concentration}")
        ws.cell(row=row, column=1).font = Font(bold=True)
        
        # HHI over time chart
        self.add_hhi_chart(ws, row + 3)
        
        # Formatting
        self.format_market_structure_sheet(ws)
    
    def create_elasticity_sheet(self, wb):
        """Create price elasticity analysis sheet"""
        
        ws = wb.create_sheet("Price Elasticity Analysis")
        
        # Headers
        headers = [
            "PRICE ELASTICITY OF DEMAND ANALYSIS",
            "Regression Analysis: Log(Quantity) = α + β*Log(Price) + Controls",
            "",
            "Variable", "Coefficient", "Standard Error", "T-Statistic", "P-Value", "Significance"
        ]
        
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=i, column=1, value=header)
            if i <= 2:
                cell.font = Font(bold=True, size=14 if i == 1 else 12)
            elif i == 4:
                cell.font = Font(bold=True)
        
        # Perform elasticity regression
        elasticity_data = self.market_data.copy()
        elasticity_data['Log_Price'] = np.log(elasticity_data['Competitive_Price'])
        elasticity_data['Log_Quantity'] = np.log(elasticity_data['Competitive_Quantity'])
        elasticity_data['Time_Trend'] = range(len(elasticity_data))
        elasticity_data['Month'] = elasticity_data['Date'].dt.month
        elasticity_data['Seasonal'] = np.sin(2 * np.pi * elasticity_data['Month'] / 12)
        
        # Simple regression for Excel display
        from sklearn.linear_model import LinearRegression
        X = elasticity_data[['Log_Price', 'Time_Trend', 'Seasonal']].values
        y = elasticity_data['Log_Quantity'].values
        
        model = LinearRegression()
        model.fit(X, y)
        
        # Calculate R-squared
        y_pred = model.predict(X)
        r_squared = 1 - (np.sum((y - y_pred) ** 2) / np.sum((y - np.mean(y)) ** 2))
        
        # Regression results
        variables = ['Constant', 'Log(Price)', 'Time Trend', 'Seasonal']
        coefficients = [model.intercept_] + list(model.coef_)
        
        row = 5
        for var, coef in zip(variables, coefficients):
            ws.cell(row=row, column=1, value=var)
            ws.cell(row=row, column=2, value=round(coef, 4))
            row += 1
        
        # R-squared
        row += 1
        ws.cell(row=row, column=1, value="R-Squared")
        ws.cell(row=row, column=2, value=round(r_squared, 4))
        ws.cell(row=row, column=1).font = Font(bold=True)
        ws.cell(row=row, column=2).font = Font(bold=True)
        
        # Price elasticity interpretation
        price_elasticity = model.coef_[0]
        row += 2
        ws.cell(row=row, column=1, value="PRICE ELASTICITY INTERPRETATION")
        ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        
        row += 1
        ws.cell(row=row, column=1, value=f"Price Elasticity: {price_elasticity:.3f}")
        ws.cell(row=row, column=1).font = Font(bold=True)
        
        row += 1
        if abs(price_elasticity) > 1:
            elasticity_type = "Elastic (demand is price-sensitive)"
        else:
            elasticity_type = "Inelastic (demand is price-insensitive)"
        ws.cell(row=row, column=1, value=elasticity_type)
        
        # Elasticity chart
        self.add_elasticity_chart(ws, row + 3)
        
        # Formatting
        self.format_elasticity_sheet(ws)
    
    def create_damages_sheet(self, wb):
        """Create damages calculation sheet"""
        
        ws = wb.create_sheet("Damages Calculation")
        
        # Headers
        headers = [
            "ANTITRUST DAMAGES CALCULATION",
            "Overcharge Analysis: Collusive Prices vs Competitive Prices",
            "",
            "Firm", "Market Share", "Avg Overcharge", "Total Quantity", "Unit Damages", "Total Damages", "Damages %"
        ]
        
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=i, column=1, value=header)
            if i <= 2:
                cell.font = Font(bold=True, size=14 if i == 1 else 12)
            elif i == 4:
                cell.font = Font(bold=True)
        
        # Calculate damages by firm
        firm_data_with_damages = self.firm_data.copy()
        firm_data_with_damages['Total_Damages'] = firm_data_with_damages['Price_Overcharge'] * firm_data_with_damages['Collusive_Quantity']
        
        firm_damages = firm_data_with_damages.groupby('Firm').agg({
            'Market_Share': 'first',
            'Price_Overcharge': 'mean',
            'Collusive_Quantity': 'sum',
            'Total_Damages': 'sum'
        }).sort_values('Total_Damages', ascending=False)
        
        total_damages = firm_damages['Total_Damages'].sum()
        
        # Data rows
        row = 5
        for firm, data in firm_damages.iterrows():
            ws.cell(row=row, column=1, value=firm)
            ws.cell(row=row, column=2, value=f"{data['Market_Share']:.1%}")
            ws.cell(row=row, column=3, value=f"${data['Price_Overcharge']:.2f}")
            ws.cell(row=row, column=4, value=f"{data['Collusive_Quantity']:,.0f}")
            ws.cell(row=row, column=5, value=f"${data['Price_Overcharge'] * data['Collusive_Quantity']:,.0f}")
            ws.cell(row=row, column=6, value=f"${data['Total_Damages']:,.0f}")
            ws.cell(row=row, column=7, value=f"{data['Total_Damages']/total_damages:.1%}")
            row += 1
        
        # Total damages
        ws.cell(row=row, column=1, value="TOTAL DAMAGES")
        ws.cell(row=row, column=6, value=f"${total_damages:,.0f}")
        ws.cell(row=row, column=1).font = Font(bold=True)
        ws.cell(row=row, column=6).font = Font(bold=True)
        
        # Damages over time
        row += 3
        ws.cell(row=row, column=1, value="DAMAGES OVER TIME")
        ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        
        # Time series data
        period_damages = firm_data_with_damages.groupby('Date').agg({
            'Total_Damages': 'sum',
            'Price_Overcharge': 'mean'
        }).reset_index()
        
        row += 2
        headers_time = ["Date", "Monthly Damages", "Cumulative Damages", "Avg Overcharge"]
        for j, header in enumerate(headers_time, 1):
            ws.cell(row=row, column=j, value=header).font = Font(bold=True)
        
        row += 1
        cumulative = 0
        for _, period in period_damages.iterrows():
            cumulative += period['Total_Damages']
            ws.cell(row=row, column=1, value=period['Date'].strftime('%Y-%m'))
            ws.cell(row=row, column=2, value=f"${period['Total_Damages']:,.0f}")
            ws.cell(row=row, column=3, value=f"${cumulative:,.0f}")
            ws.cell(row=row, column=4, value=f"${period['Price_Overcharge']:.2f}")
            row += 1
        
        # Damages chart
        self.add_damages_chart(ws, row + 3)
        
        # Formatting
        self.format_damages_sheet(ws)
    
    def create_summary_sheet(self, wb):
        """Create executive summary sheet"""
        
        ws = wb.create_sheet("Executive Summary")
        
        # Calculate key metrics
        firm_data_with_damages = self.firm_data.copy()
        firm_data_with_damages['Total_Damages'] = firm_data_with_damages['Price_Overcharge'] * firm_data_with_damages['Collusive_Quantity']
        
        total_damages = firm_data_with_damages['Total_Damages'].sum()
        avg_overcharge = self.market_data['Price_Overcharge'].mean()
        market_shares = self.firm_data.groupby('Firm')['Market_Share'].first()
        hhi = (market_shares ** 2).sum() * 10000
        
        # Headers and content
        content = [
            "ANTITRUST EXPERT REPORT - EXECUTIVE SUMMARY",
            "Bottled Water Market Price-Fixing Case",
            "",
            "KEY FINDINGS:",
            f"• Total Antitrust Damages: ${total_damages:,.0f}",
            f"• Average Price Overcharge: ${avg_overcharge:.2f} per unit",
            f"• Market Concentration (HHI): {hhi:.0f}",
            f"• Collusion Period: {len(self.market_data[self.market_data['Price_Overcharge'] > 0])} months",
            "",
            "MARKET STRUCTURE:",
            f"• Leading Firm: {market_shares.index[0]} ({market_shares.iloc[0]:.1%} market share)",
            f"• Top 3 Firms: {market_shares.iloc[:3].sum():.1%} combined market share",
            f"• Market Concentration: {'Highly' if hhi > 2500 else 'Moderately' if hhi > 1500 else 'Un'}concentrated",
            "",
            "ECONOMIC IMPACT:",
            f"• Consumer Harm: ${total_damages:,.0f} in overcharges",
            f"• Quantity Reduction: {self.firm_data['Quantity_Reduction'].sum():,.0f} units",
            f"• Revenue Impact: ${firm_data_with_damages['Revenue_Increase'].sum():,.0f} additional revenue to firms",
            "",
            "METHODOLOGY:",
            "• Market share analysis using HHI",
            "• Price elasticity estimation via regression",
            "• Damages calculation: (Collusive Price - Competitive Price) × Quantity",
            "• But-for analysis comparing actual vs competitive scenarios"
        ]
        
        for i, line in enumerate(content, 1):
            cell = ws.cell(row=i, column=1, value=line)
            if i == 1:
                cell.font = Font(bold=True, size=16)
            elif i == 2:
                cell.font = Font(bold=True, size=14)
            elif line.startswith("•"):
                cell.font = Font(size=11)
            elif line.endswith(":"):
                cell.font = Font(bold=True, size=12)
        
        # Formatting
        self.format_summary_sheet(ws)
    
    def create_data_sheet(self, wb):
        """Create raw data sheet"""
        
        ws = wb.create_sheet("Raw Data")
        
        # Add firm-level data
        for r in dataframe_to_rows(self.firm_data, index=False, header=True):
            ws.append(r)
        
        # Formatting
        self.format_data_sheet(ws)
    
    def add_hhi_chart(self, ws, start_row):
        """Add HHI over time chart"""
        
        # Create HHI data
        hhi_data = self.market_data[['Date', 'HHI']].drop_duplicates()
        
        # Add chart
        chart = LineChart()
        chart.title = "Market Concentration (HHI) Over Time"
        chart.style = 13
        
        # Add data
        data = Reference(ws, min_col=1, min_row=start_row, max_row=start_row + len(hhi_data))
        chart.add_data(data, titles_from_data=True)
        
        # Position chart
        ws.add_chart(chart, f"A{start_row}")
    
    def add_elasticity_chart(self, ws, start_row):
        """Add price elasticity scatter plot"""
        
        # Create elasticity data
        elasticity_data = self.market_data.copy()
        elasticity_data['Log_Price'] = np.log(elasticity_data['Competitive_Price'])
        elasticity_data['Log_Quantity'] = np.log(elasticity_data['Competitive_Quantity'])
        
        # Add chart
        chart = LineChart()
        chart.title = "Price Elasticity of Demand"
        chart.style = 13
        
        # Add data
        data = Reference(ws, min_col=1, min_row=start_row, max_row=start_row + len(elasticity_data))
        chart.add_data(data, titles_from_data=True)
        
        # Position chart
        ws.add_chart(chart, f"A{start_row}")
    
    def add_damages_chart(self, ws, start_row):
        """Add damages over time chart"""
        
        # Create damages data
        firm_data_with_damages = self.firm_data.copy()
        firm_data_with_damages['Total_Damages'] = firm_data_with_damages['Price_Overcharge'] * firm_data_with_damages['Collusive_Quantity']
        period_damages = firm_data_with_damages.groupby('Date')['Total_Damages'].sum().reset_index()
        
        # Add chart
        chart = LineChart()
        chart.title = "Monthly Antitrust Damages"
        chart.style = 13
        
        # Add data
        data = Reference(ws, min_col=1, min_row=start_row, max_row=start_row + len(period_damages))
        chart.add_data(data, titles_from_data=True)
        
        # Position chart
        ws.add_chart(chart, f"A{start_row}")
    
    def format_market_structure_sheet(self, ws):
        """Format market structure sheet"""
        self.apply_standard_formatting(ws)
    
    def format_elasticity_sheet(self, ws):
        """Format elasticity sheet"""
        self.apply_standard_formatting(ws)
    
    def format_damages_sheet(self, ws):
        """Format damages sheet"""
        self.apply_standard_formatting(ws)
    
    def format_summary_sheet(self, ws):
        """Format summary sheet"""
        self.apply_standard_formatting(ws)
    
    def format_data_sheet(self, ws):
        """Format data sheet"""
        self.apply_standard_formatting(ws)
    
    def apply_standard_formatting(self, ws):
        """Apply standard formatting to worksheet"""
        
        # Header formatting
        for row in ws.iter_rows(min_row=1, max_row=4):
            for cell in row:
                if cell.value:
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

def main():
    """Generate the Excel model"""
    print("Generating Excel model...")
    
    generator = ExcelModelGenerator()
    wb = generator.create_excel_model()
    
    print("Excel model generation complete!")
    print("File saved as 'Antitrust_Analysis_Model.xlsx'")
    
    return generator

if __name__ == "__main__":
    generator = main()
