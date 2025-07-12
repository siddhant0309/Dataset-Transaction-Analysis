"""
Antitrust Pricing Case - Main Analysis Script
Runs the complete analysis pipeline from data generation to report creation
"""

import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Import our custom modules
from data_generator import BottledWaterMarketSimulator
from economic_analysis import AntitrustEconomicAnalysis
from excel_model_generator import ExcelModelGenerator
from expert_report_generator import ExpertReportGenerator

def main():
    """Run the complete antitrust analysis pipeline"""
    
    print("="*80)
    print("ANTITRUST PRICING CASE - EXPERT REPORT SIMULATION")
    print("="*80)
    print(f"Analysis started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Step 1: Generate market data
        print("STEP 1: Generating market data...")
        print("-" * 40)
        
        simulator = BottledWaterMarketSimulator(n_firms=5, n_periods=60)
        firm_data = simulator.generate_market_data()
        market_data = simulator.calculate_market_metrics(firm_data)
        
        print(f"✓ Generated data for {len(firm_data)} firm-period observations")
        print(f"✓ Market data spans {len(market_data)} periods")
        print(f"✓ Date range: {market_data['Date'].min()} to {market_data['Date'].max()}")
        print()
        
        # Step 2: Run economic analysis
        print("STEP 2: Running economic analysis...")
        print("-" * 40)
        
        analysis = AntitrustEconomicAnalysis('firm_level_data.csv', 'market_level_data.csv')
        
        # Market structure analysis
        print("  • Calculating market structure and HHI...")
        market_analysis = analysis.calculate_market_shares_and_hhi()
        
        # Elasticity analysis
        print("  • Estimating price elasticity of demand...")
        elasticity_analysis = analysis.estimate_price_elasticity()
        
        # Damages calculation
        print("  • Calculating antitrust damages...")
        damages_analysis = analysis.calculate_damages()
        
        # Create visualizations
        print("  • Creating visualizations...")
        analysis.create_visualizations()
        
        print("✓ Economic analysis complete")
        print()
        
        # Step 3: Generate Excel model
        print("STEP 3: Generating Excel model...")
        print("-" * 40)
        
        excel_generator = ExcelModelGenerator('firm_level_data.csv', 'market_level_data.csv')
        excel_workbook = excel_generator.create_excel_model()
        
        print("✓ Excel model generated: 'Antitrust_Analysis_Model.xlsx'")
        print()
        
        # Step 4: Generate expert report
        print("STEP 4: Generating expert report...")
        print("-" * 40)
        
        report_generator = ExpertReportGenerator('firm_level_data.csv', 'market_level_data.csv')
        expert_report = report_generator.create_expert_report()
        
        print("✓ Expert report generated: 'Expert_Report_Antitrust_Case.docx'")
        print()
        
        # Step 5: Display summary results
        print("STEP 5: Analysis Summary")
        print("-" * 40)
        
        # Calculate key metrics
        firm_data_with_damages = firm_data.copy()
        firm_data_with_damages['Total_Damages'] = firm_data_with_damages['Price_Overcharge'] * firm_data_with_damages['Collusive_Quantity']
        
        total_damages = firm_data_with_damages['Total_Damages'].sum()
        avg_overcharge = market_data['Price_Overcharge'].mean()
        market_shares = firm_data.groupby('Firm')['Market_Share'].first()
        hhi = (market_shares ** 2).sum() * 10000
        collusion_periods = len(market_data[market_data['Price_Overcharge'] > 0])
        
        print(f"📊 MARKET STRUCTURE:")
        print(f"   • HHI: {hhi:.0f} ({'Highly' if hhi > 2500 else 'Moderately' if hhi > 1500 else 'Un'}concentrated)")
        print(f"   • Leading firm: {market_shares.index[0]} ({market_shares.iloc[0]:.1%} market share)")
        print(f"   • Top 3 firms: {market_shares.iloc[:3].sum():.1%} combined market share")
        print()
        
        print(f"💰 DAMAGES ANALYSIS:")
        print(f"   • Total damages: ${total_damages:,.0f}")
        print(f"   • Average overcharge: ${avg_overcharge:.2f} per unit")
        print(f"   • Collusion periods: {collusion_periods} months")
        print(f"   • Price increase: {(market_data['Collusive_Price'].mean() / market_data['Competitive_Price'].mean() - 1) * 100:.1f}%")
        print()
        
        print(f"📈 ELASTICITY ANALYSIS:")
        print(f"   • Price elasticity: {elasticity_analysis['elasticity']:.3f}")
        print(f"   • R-squared: {elasticity_analysis['r_squared']:.3f}")
        print(f"   • P-value: {elasticity_analysis['p_value']:.4f}")
        print()
        
        print(f"🏢 TOP 3 FIRMS BY DAMAGES:")
        firm_damages = firm_data_with_damages.groupby('Firm')['Total_Damages'].sum().sort_values(ascending=False)
        for i, (firm, damages) in enumerate(firm_damages.head(3).items(), 1):
            print(f"   {i}. {firm}: ${damages:,.0f}")
        print()
        
        # Step 6: File summary
        print("STEP 6: Generated Files")
        print("-" * 40)
        
        files_created = [
            "firm_level_data.csv - Detailed firm-level data",
            "market_level_data.csv - Market-level aggregated data", 
            "antitrust_analysis_charts.png - Comprehensive visualizations",
            "Antitrust_Analysis_Model.xlsx - Excel model with multiple worksheets",
            "Expert_Report_Antitrust_Case.docx - Professional expert report"
        ]
        
        for file in files_created:
            print(f"✓ {file}")
        print()
        
        print("="*80)
        print("ANALYSIS COMPLETE!")
        print("="*80)
        print(f"Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        print("Next steps:")
        print("1. Review the Excel model for detailed calculations")
        print("2. Examine the expert report for litigation presentation")
        print("3. Use the visualizations for court exhibits")
        print("4. Customize the report with specific case details")
        print()
        
        return {
            'firm_data': firm_data,
            'market_data': market_data,
            'analysis': analysis,
            'total_damages': total_damages,
            'avg_overcharge': avg_overcharge,
            'hhi': hhi,
            'elasticity': elasticity_analysis['elasticity']
        }
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        print("Please check the error message and try again.")
        return None

def display_quick_stats():
    """Display quick statistics from the analysis"""
    
    try:
        # Load data if files exist
        if os.path.exists('firm_level_data.csv'):
            firm_data = pd.read_csv('firm_level_data.csv')
            market_data = pd.read_csv('market_level_data.csv')
            
            # Calculate key metrics
            total_damages = firm_data['Total_Damages'].sum()
            avg_overcharge = market_data['Price_Overcharge'].mean()
            market_shares = firm_data.groupby('Firm')['Market_Share'].first()
            hhi = (market_shares ** 2).sum() * 10000
            
            print("QUICK STATS:")
            print(f"Total Damages: ${total_damages:,.0f}")
            print(f"Average Overcharge: ${avg_overcharge:.2f}")
            print(f"HHI: {hhi:.0f}")
            print(f"Leading Firm: {market_shares.index[0]} ({market_shares.iloc[0]:.1%})")
            
        else:
            print("No data files found. Run the main analysis first.")
            
    except Exception as e:
        print(f"Error loading data: {str(e)}")

if __name__ == "__main__":
    # Check if user wants quick stats or full analysis
    if len(sys.argv) > 1 and sys.argv[1] == '--stats':
        display_quick_stats()
    else:
        results = main()
        
        if results:
            print("\n🎯 Analysis successfully completed!")
            print("All deliverables have been generated and are ready for review.")
        else:
            print("\n❌ Analysis failed. Please check the error messages above.")
