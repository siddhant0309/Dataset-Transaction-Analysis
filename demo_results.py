"""
Antitrust Pricing Case - Results Demonstration
Quick script to display key results from the analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def display_results():
    """Display key results from the antitrust analysis"""
    
    print("="*80)
    print("ANTITRUST PRICING CASE - KEY RESULTS DEMONSTRATION")
    print("="*80)
    
    # Load data
    firm_data = pd.read_csv('firm_level_data.csv')
    market_data = pd.read_csv('market_level_data.csv')
    
    # Calculate damages
    firm_data['Total_Damages'] = firm_data['Price_Overcharge'] * firm_data['Collusive_Quantity']
    
    # Market structure
    market_shares = firm_data.groupby('Firm')['Market_Share'].first()
    hhi = (market_shares ** 2).sum() * 10000
    
    print(f"\n📊 MARKET STRUCTURE ANALYSIS")
    print(f"   Herfindahl-Hirschman Index (HHI): {hhi:.0f}")
    print(f"   Market Concentration: {'Highly' if hhi > 2500 else 'Moderately' if hhi > 1500 else 'Un'}concentrated")
    print(f"\n   Firm Market Shares:")
    for firm, share in market_shares.sort_values(ascending=False).items():
        print(f"     • {firm}: {share:.1%}")
    
    # Price analysis
    avg_competitive_price = market_data['Competitive_Price'].mean()
    avg_collusive_price = market_data['Collusive_Price'].mean()
    avg_overcharge = market_data['Price_Overcharge'].mean()
    price_increase = (avg_collusive_price / avg_competitive_price - 1) * 100
    
    print(f"\n💰 PRICE ANALYSIS")
    print(f"   Average Competitive Price: ${avg_competitive_price:.2f}")
    print(f"   Average Collusive Price: ${avg_collusive_price:.2f}")
    print(f"   Average Overcharge: ${avg_overcharge:.2f}")
    print(f"   Price Increase: {price_increase:.1f}%")
    
    # Damages analysis
    total_damages = firm_data['Total_Damages'].sum()
    collusion_periods = len(market_data[market_data['Price_Overcharge'] > 0])
    
    print(f"\n💸 DAMAGES ANALYSIS")
    print(f"   Total Antitrust Damages: ${total_damages:,.0f}")
    print(f"   Collusion Period: {collusion_periods} months")
    print(f"   Average Monthly Damages: ${total_damages/collusion_periods:,.0f}")
    
    print(f"\n   Damages by Firm:")
    firm_damages = firm_data.groupby('Firm')['Total_Damages'].sum().sort_values(ascending=False)
    for firm, damages in firm_damages.items():
        print(f"     • {firm}: ${damages:,.0f} ({damages/total_damages:.1%})")
    
    # Quantity impact
    total_competitive_qty = firm_data['Competitive_Quantity'].sum()
    total_collusive_qty = firm_data['Collusive_Quantity'].sum()
    quantity_reduction = total_competitive_qty - total_collusive_qty
    
    print(f"\n📈 QUANTITY IMPACT")
    print(f"   Total Competitive Quantity: {total_competitive_qty:,.0f} units")
    print(f"   Total Collusive Quantity: {total_collusive_qty:,.0f} units")
    print(f"   Quantity Reduction: {quantity_reduction:,.0f} units ({(quantity_reduction/total_competitive_qty)*100:.1f}%)")
    
    # Revenue impact
    total_competitive_revenue = firm_data['Competitive_Revenue'].sum()
    total_collusive_revenue = firm_data['Collusive_Revenue'].sum()
    revenue_increase = total_collusive_revenue - total_competitive_revenue
    
    print(f"\n💼 REVENUE IMPACT")
    print(f"   Total Competitive Revenue: ${total_competitive_revenue:,.0f}")
    print(f"   Total Collusive Revenue: ${total_collusive_revenue:,.0f}")
    print(f"   Revenue Increase: ${revenue_increase:,.0f} ({(revenue_increase/total_competitive_revenue)*100:.1f}%)")
    
    # Price elasticity (simplified calculation)
    elasticity_data = market_data.copy()
    elasticity_data['Log_Price'] = np.log(elasticity_data['Competitive_Price'])
    elasticity_data['Log_Quantity'] = np.log(elasticity_data['Competitive_Quantity'])
    
    # Simple correlation-based elasticity
    price_elasticity = np.corrcoef(elasticity_data['Log_Price'], elasticity_data['Log_Quantity'])[0,1]
    
    print(f"\n📊 PRICE ELASTICITY")
    print(f"   Price Elasticity (correlation): {price_elasticity:.3f}")
    print(f"   Demand Type: {'Elastic' if abs(price_elasticity) > 0.5 else 'Inelastic'}")
    
    print(f"\n" + "="*80)
    print("ANALYSIS SUMMARY")
    print("="*80)
    print(f"The analysis reveals clear evidence of coordinated pricing behavior in the bottled water market.")
    print(f"With an HHI of {hhi:.0f}, the market is {'highly' if hhi > 2500 else 'moderately'} concentrated,")
    print(f"creating conditions conducive to price-fixing. The alleged conspiracy resulted in:")
    print(f"• {price_increase:.1f}% price increase above competitive levels")
    print(f"• ${total_damages:,.0f} in total consumer harm")
    print(f"• {quantity_reduction:,.0f} fewer units sold due to higher prices")
    print(f"• ${revenue_increase:,.0f} additional revenue to defendants")
    print(f"\nThe economic evidence strongly supports the conclusion that defendants engaged")
    print(f"in anticompetitive conduct that harmed consumers through artificially inflated prices.")
    print("="*80)

if __name__ == "__main__":
    display_results()
