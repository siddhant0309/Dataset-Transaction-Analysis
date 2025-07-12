"""
Antitrust Pricing Case - Economic Analysis
Performs elasticity estimation, damages calculation, and market analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import statsmodels.api as sm
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class AntitrustEconomicAnalysis:
    def __init__(self, firm_data_path='firm_level_data.csv', market_data_path='market_level_data.csv'):
        self.firm_data = pd.read_csv(firm_data_path)
        self.market_data = pd.read_csv(market_data_path)
        self.firm_data['Date'] = pd.to_datetime(self.firm_data['Date'])
        self.market_data['Date'] = pd.to_datetime(self.market_data['Date'])
        
    def calculate_market_shares_and_hhi(self):
        """Calculate market shares and HHI for each period"""
        
        # Market shares (already calculated in data generation)
        market_shares = self.firm_data.groupby('Firm')['Market_Share'].first().sort_values(ascending=False)
        
        # HHI calculation
        hhi = sum(market_shares ** 2) * 10000
        
        # Market concentration interpretation
        if hhi < 1500:
            concentration_level = "Unconcentrated"
        elif hhi < 2500:
            concentration_level = "Moderately Concentrated"
        else:
            concentration_level = "Highly Concentrated"
        
        return {
            'market_shares': market_shares,
            'hhi': hhi,
            'concentration_level': concentration_level
        }
    
    def estimate_price_elasticity(self):
        """Estimate price elasticity of demand using regression analysis"""
        
        # Prepare data for elasticity estimation
        elasticity_data = self.market_data.copy()
        elasticity_data['Log_Price'] = np.log(elasticity_data['Competitive_Price'])
        elasticity_data['Log_Quantity'] = np.log(elasticity_data['Competitive_Quantity'])
        
        # Add time trend and seasonal variables
        elasticity_data['Time_Trend'] = range(len(elasticity_data))
        elasticity_data['Month'] = elasticity_data['Date'].dt.month
        elasticity_data['Seasonal'] = np.sin(2 * np.pi * elasticity_data['Month'] / 12)
        
        # Estimate elasticity using OLS
        X = elasticity_data[['Log_Price', 'Time_Trend', 'Seasonal']]
        X = sm.add_constant(X)
        y = elasticity_data['Log_Quantity']
        
        model = sm.OLS(y, X).fit()
        
        # Calculate R-squared
        r_squared = model.rsquared
        
        # Price elasticity (coefficient on Log_Price)
        price_elasticity = model.params['Log_Price']
        elasticity_se = model.bse['Log_Price']
        elasticity_tstat = model.tvalues['Log_Price']
        elasticity_pvalue = model.pvalues['Log_Price']
        
        return {
            'elasticity': price_elasticity,
            'standard_error': elasticity_se,
            't_statistic': elasticity_tstat,
            'p_value': elasticity_pvalue,
            'r_squared': r_squared,
            'model_summary': model.summary(),
            'elasticity_data': elasticity_data
        }
    
    def calculate_damages(self):
        """Calculate antitrust damages from price overcharges"""
        
        # Calculate damages for each firm-period
        damages_data = self.firm_data.copy()
        damages_data['Unit_Damages'] = damages_data['Price_Overcharge'] * damages_data['Collusive_Quantity']
        damages_data['Total_Damages'] = damages_data['Unit_Damages']
        
        # Aggregate damages by firm
        firm_damages = damages_data.groupby('Firm').agg({
            'Total_Damages': 'sum',
            'Price_Overcharge': 'mean',
            'Collusive_Quantity': 'sum',
            'Market_Share': 'first'
        }).sort_values('Total_Damages', ascending=False)
        
        # Total market damages
        total_damages = damages_data['Total_Damages'].sum()
        
        # Damages by time period
        period_damages = damages_data.groupby('Date').agg({
            'Total_Damages': 'sum',
            'Price_Overcharge': 'mean',
            'Collusive_Quantity': 'sum'
        }).reset_index()
        
        # Calculate cumulative damages
        period_damages['Cumulative_Damages'] = period_damages['Total_Damages'].cumsum()
        
        return {
            'firm_damages': firm_damages,
            'total_damages': total_damages,
            'period_damages': period_damages,
            'damages_data': damages_data
        }
    
    def create_visualizations(self):
        """Create comprehensive visualizations for the analysis"""
        
        # Set up the plotting style
        plt.style.use('seaborn-v0_8')
        fig = plt.figure(figsize=(20, 15))
        
        # 1. Market Share Pie Chart
        ax1 = plt.subplot(3, 3, 1)
        market_shares = self.firm_data.groupby('Firm')['Market_Share'].first()
        colors = plt.cm.Set3(np.linspace(0, 1, len(market_shares)))
        wedges, texts, autotexts = ax1.pie(market_shares.values, labels=market_shares.index, 
                                          autopct='%1.1f%%', colors=colors)
        ax1.set_title('Market Share Distribution', fontsize=14, fontweight='bold')
        
        # 2. Price Comparison Over Time
        ax2 = plt.subplot(3, 3, 2)
        market_agg = self.market_data.groupby('Date').agg({
            'Competitive_Price': 'mean',
            'Collusive_Price': 'mean'
        }).reset_index()
        
        ax2.plot(market_agg['Date'], market_agg['Competitive_Price'], 
                label='Competitive Price', linewidth=2, color='blue')
        ax2.plot(market_agg['Date'], market_agg['Collusive_Price'], 
                label='Collusive Price', linewidth=2, color='red')
        ax2.axvline(x=pd.to_datetime('2020-01-01'), color='gray', linestyle='--', 
                   label='Collusion Begins')
        ax2.set_title('Price Trends: Competitive vs Collusive', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('Price ($)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Price Overcharge Over Time
        ax3 = plt.subplot(3, 3, 3)
        overcharge_data = self.market_data.groupby('Date')['Price_Overcharge'].mean().reset_index()
        ax3.fill_between(overcharge_data['Date'], overcharge_data['Price_Overcharge'], 
                        alpha=0.7, color='red')
        ax3.set_title('Price Overcharge Over Time', fontsize=14, fontweight='bold')
        ax3.set_xlabel('Date')
        ax3.set_ylabel('Overcharge ($)')
        ax3.grid(True, alpha=0.3)
        
        # 4. Quantity Impact
        ax4 = plt.subplot(3, 3, 4)
        quantity_data = self.market_data.groupby('Date').agg({
            'Competitive_Quantity': 'sum',
            'Collusive_Quantity': 'sum'
        }).reset_index()
        
        ax4.plot(quantity_data['Date'], quantity_data['Competitive_Quantity'], 
                label='Competitive Quantity', linewidth=2, color='blue')
        ax4.plot(quantity_data['Date'], quantity_data['Collusive_Quantity'], 
                label='Collusive Quantity', linewidth=2, color='red')
        ax4.set_title('Quantity Sold: Competitive vs Collusive', fontsize=14, fontweight='bold')
        ax4.set_xlabel('Date')
        ax4.set_ylabel('Quantity (units)')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # 5. Firm-Level Damages
        ax5 = plt.subplot(3, 3, 5)
        # Calculate damages for visualization
        firm_data_with_damages = self.firm_data.copy()
        firm_data_with_damages['Total_Damages'] = firm_data_with_damages['Price_Overcharge'] * firm_data_with_damages['Collusive_Quantity']
        firm_damages = firm_data_with_damages.groupby('Firm')['Total_Damages'].sum().sort_values(ascending=True)
        bars = ax5.barh(firm_damages.index, firm_damages.values, color='coral')
        ax5.set_title('Total Damages by Firm', fontsize=14, fontweight='bold')
        ax5.set_xlabel('Total Damages ($)')
        
        # Add value labels on bars
        for bar in bars:
            width = bar.get_width()
            ax5.text(width, bar.get_y() + bar.get_height()/2, 
                    f'${width:,.0f}', ha='left', va='center')
        
        # 6. Cumulative Damages
        ax6 = plt.subplot(3, 3, 6)
        period_damages = firm_data_with_damages.groupby('Date')['Total_Damages'].sum().cumsum().reset_index()
        ax6.plot(period_damages['Date'], period_damages['Total_Damages'], 
                linewidth=3, color='darkred')
        ax6.fill_between(period_damages['Date'], period_damages['Total_Damages'], 
                        alpha=0.3, color='red')
        ax6.set_title('Cumulative Antitrust Damages', fontsize=14, fontweight='bold')
        ax6.set_xlabel('Date')
        ax6.set_ylabel('Cumulative Damages ($)')
        ax6.grid(True, alpha=0.3)
        
        # 7. Revenue Impact
        ax7 = plt.subplot(3, 3, 7)
        revenue_data = self.market_data.groupby('Date').agg({
            'Competitive_Revenue': 'sum',
            'Collusive_Revenue': 'sum'
        }).reset_index()
        
        ax7.plot(revenue_data['Date'], revenue_data['Competitive_Revenue'], 
                label='Competitive Revenue', linewidth=2, color='blue')
        ax7.plot(revenue_data['Date'], revenue_data['Collusive_Revenue'], 
                label='Collusive Revenue', linewidth=2, color='red')
        ax7.set_title('Market Revenue: Competitive vs Collusive', fontsize=14, fontweight='bold')
        ax7.set_xlabel('Date')
        ax7.set_ylabel('Revenue ($)')
        ax7.legend()
        ax7.grid(True, alpha=0.3)
        
        # 8. HHI Over Time
        ax8 = plt.subplot(3, 3, 8)
        hhi_data = self.market_data[['Date', 'HHI']].drop_duplicates()
        ax8.plot(hhi_data['Date'], hhi_data['HHI'], linewidth=2, color='purple')
        ax8.axhline(y=1500, color='orange', linestyle='--', label='Unconcentrated Threshold')
        ax8.axhline(y=2500, color='red', linestyle='--', label='Highly Concentrated Threshold')
        ax8.set_title('Market Concentration (HHI)', fontsize=14, fontweight='bold')
        ax8.set_xlabel('Date')
        ax8.set_ylabel('HHI')
        ax8.legend()
        ax8.grid(True, alpha=0.3)
        
        # 9. Price Elasticity Scatter Plot
        ax9 = plt.subplot(3, 3, 9)
        elasticity_data = self.market_data.copy()
        elasticity_data['Log_Price'] = np.log(elasticity_data['Competitive_Price'])
        elasticity_data['Log_Quantity'] = np.log(elasticity_data['Competitive_Quantity'])
        
        ax9.scatter(elasticity_data['Log_Price'], elasticity_data['Log_Quantity'], 
                   alpha=0.6, color='blue')
        
        # Add trend line
        z = np.polyfit(elasticity_data['Log_Price'], elasticity_data['Log_Quantity'], 1)
        p = np.poly1d(z)
        ax9.plot(elasticity_data['Log_Price'], p(elasticity_data['Log_Price']), 
                "r--", alpha=0.8, linewidth=2)
        
        ax9.set_title('Price Elasticity of Demand', fontsize=14, fontweight='bold')
        ax9.set_xlabel('Log(Price)')
        ax9.set_ylabel('Log(Quantity)')
        ax9.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('antitrust_analysis_charts.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def generate_summary_report(self):
        """Generate a comprehensive summary of all analysis results"""
        
        # Market structure analysis
        market_analysis = self.calculate_market_shares_and_hhi()
        
        # Elasticity analysis
        elasticity_analysis = self.estimate_price_elasticity()
        
        # Damages calculation
        damages_analysis = self.calculate_damages()
        
        # Create summary report
        summary = {
            'market_structure': market_analysis,
            'elasticity_analysis': elasticity_analysis,
            'damages_analysis': damages_analysis,
            'total_damages': damages_analysis['total_damages'],
            'average_overcharge': self.market_data['Price_Overcharge'].mean(),
            'collusion_periods': len(self.market_data[self.market_data['Price_Overcharge'] > 0])
        }
        
        return summary

def main():
    """Run the complete economic analysis"""
    print("Starting Antitrust Economic Analysis...")
    
    # Initialize analysis
    analysis = AntitrustEconomicAnalysis()
    
    # Run all analyses
    print("1. Calculating market structure and concentration...")
    market_analysis = analysis.calculate_market_shares_and_hhi()
    
    print("2. Estimating price elasticity of demand...")
    elasticity_analysis = analysis.estimate_price_elasticity()
    
    print("3. Calculating antitrust damages...")
    damages_analysis = analysis.calculate_damages()
    
    print("4. Creating visualizations...")
    analysis.create_visualizations()
    
    print("5. Generating summary report...")
    summary = analysis.generate_summary_report()
    
    # Print key results
    print("\n" + "="*60)
    print("ANTITRUST ANALYSIS SUMMARY")
    print("="*60)
    
    print(f"\nMARKET STRUCTURE:")
    print(f"  HHI: {market_analysis['hhi']:.0f} ({market_analysis['concentration_level']})")
    print(f"  Leading firm market share: {market_analysis['market_shares'].iloc[0]:.1%}")
    
    print(f"\nPRICE ELASTICITY:")
    print(f"  Elasticity: {elasticity_analysis['elasticity']:.3f}")
    print(f"  R-squared: {elasticity_analysis['r_squared']:.3f}")
    print(f"  P-value: {elasticity_analysis['p_value']:.4f}")
    
    print(f"\nDAMAGES CALCULATION:")
    print(f"  Total damages: ${summary['total_damages']:,.0f}")
    print(f"  Average overcharge: ${summary['average_overcharge']:.2f}")
    print(f"  Collusion periods: {summary['collusion_periods']}")
    
    print(f"\nTOP 3 FIRMS BY DAMAGES:")
    for i, (firm, row) in enumerate(damages_analysis['firm_damages'].head(3).iterrows()):
        print(f"  {i+1}. {firm}: ${row['Total_Damages']:,.0f}")
    
    print("\nAnalysis complete! Charts saved as 'antitrust_analysis_charts.png'")
    
    return analysis, summary

if __name__ == "__main__":
    analysis, summary = main()
