"""
Antitrust Pricing Case - Data Generator
Simulates bottled water market data for collusive vs competitive scenarios
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

class BottledWaterMarketSimulator:
    def __init__(self, n_firms=5, n_periods=60):
        self.n_firms = n_firms
        self.n_periods = n_periods
        self.firm_names = ['AquaPure', 'Crystal Springs', 'Mountain Dew Water', 
                          'PureLife', 'ClearChoice']
        
    def generate_market_data(self):
        """Generate comprehensive market data for both competitive and collusive scenarios"""
        
        # Market structure parameters
        market_shares = [0.35, 0.25, 0.20, 0.15, 0.05]  # Leading firm has 35% share
        base_demand = 1000000  # Base monthly demand in units
        
        # Generate time series
        dates = pd.date_range(start='2019-01-01', periods=self.n_periods, freq='M')
        
        data = []
        
        for period in range(self.n_periods):
            # Competitive scenario (baseline)
            competitive_price = 1.50 + 0.02 * period + np.random.normal(0, 0.05)
            competitive_price = max(1.20, competitive_price)  # Price floor
            
            # Collusive scenario (starts after period 12 - collusion begins)
            if period < 12:
                collusive_price = competitive_price
            else:
                # Collusion raises prices by 15-25% above competitive
                price_premium = 0.15 + 0.10 * (period - 12) / 48  # Gradual increase
                collusive_price = competitive_price * (1 + price_premium)
            
            # Demand elasticity effects
            price_elasticity = -1.2  # Elastic demand
            
            # Competitive demand
            competitive_demand = base_demand * (competitive_price / 1.50) ** price_elasticity
            competitive_demand *= (1 + 0.01 * period)  # Slight growth trend
            
            # Collusive demand (lower due to higher prices)
            collusive_demand = base_demand * (collusive_price / 1.50) ** price_elasticity
            collusive_demand *= (1 + 0.01 * period)
            
            # Add seasonal effects
            seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * period / 12)  # Summer peak
            competitive_demand *= seasonal_factor
            collusive_demand *= seasonal_factor
            
            # Add random noise
            competitive_demand *= np.random.normal(1, 0.05)
            collusive_demand *= np.random.normal(1, 0.05)
            
            # Generate firm-level data
            for firm_idx, firm_name in enumerate(self.firm_names):
                market_share = market_shares[firm_idx]
                
                # Competitive scenario
                firm_competitive_qty = competitive_demand * market_share
                firm_competitive_revenue = firm_competitive_qty * competitive_price
                
                # Collusive scenario
                firm_collusive_qty = collusive_demand * market_share
                firm_collusive_revenue = firm_collusive_qty * collusive_price
                
                # Calculate costs (assume constant marginal cost)
                marginal_cost = 0.80 + np.random.normal(0, 0.05)
                marginal_cost = max(0.60, marginal_cost)
                
                # Profits
                competitive_profit = (competitive_price - marginal_cost) * firm_competitive_qty
                collusive_profit = (collusive_price - marginal_cost) * firm_collusive_qty
                
                data.append({
                    'Date': dates[period],
                    'Period': period + 1,
                    'Firm': firm_name,
                    'Market_Share': market_share,
                    'Competitive_Price': round(competitive_price, 2),
                    'Collusive_Price': round(collusive_price, 2),
                    'Competitive_Quantity': int(firm_competitive_qty),
                    'Collusive_Quantity': int(firm_collusive_qty),
                    'Competitive_Revenue': round(firm_competitive_revenue, 2),
                    'Collusive_Revenue': round(firm_collusive_revenue, 2),
                    'Marginal_Cost': round(marginal_cost, 2),
                    'Competitive_Profit': round(competitive_profit, 2),
                    'Collusive_Profit': round(collusive_profit, 2),
                    'Price_Overcharge': round(collusive_price - competitive_price, 2),
                    'Quantity_Reduction': int(firm_competitive_qty - firm_collusive_qty),
                    'Revenue_Increase': round(firm_collusive_revenue - firm_competitive_revenue, 2),
                    'Profit_Increase': round(collusive_profit - competitive_profit, 2)
                })
        
        return pd.DataFrame(data)
    
    def calculate_market_metrics(self, df):
        """Calculate market concentration and other metrics"""
        
        # Market-level aggregation
        market_data = df.groupby('Date').agg({
            'Competitive_Price': 'mean',
            'Collusive_Price': 'mean',
            'Competitive_Quantity': 'sum',
            'Collusive_Quantity': 'sum',
            'Competitive_Revenue': 'sum',
            'Collusive_Revenue': 'sum',
            'Price_Overcharge': 'mean'
        }).reset_index()
        
        # Calculate HHI for each period
        hhi_data = []
        for date in df['Date'].unique():
            period_data = df[df['Date'] == date]
            hhi = sum(period_data['Market_Share'] ** 2) * 10000  # HHI in standard units
            hhi_data.append({'Date': date, 'HHI': hhi})
        
        hhi_df = pd.DataFrame(hhi_data)
        market_data = market_data.merge(hhi_df, on='Date')
        
        return market_data

def main():
    """Generate and save the market data"""
    simulator = BottledWaterMarketSimulator()
    
    # Generate data
    print("Generating market data...")
    firm_data = simulator.generate_market_data()
    market_data = simulator.calculate_market_metrics(firm_data)
    
    # Save to CSV files
    firm_data.to_csv('firm_level_data.csv', index=False)
    market_data.to_csv('market_level_data.csv', index=False)
    
    print(f"Generated data for {len(firm_data)} firm-period observations")
    print(f"Market data spans {len(market_data)} periods")
    print(f"Date range: {market_data['Date'].min()} to {market_data['Date'].max()}")
    
    # Display summary statistics
    print("\n=== MARKET SUMMARY ===")
    print(f"Average competitive price: ${market_data['Competitive_Price'].mean():.2f}")
    print(f"Average collusive price: ${market_data['Collusive_Price'].mean():.2f}")
    print(f"Average price overcharge: ${market_data['Price_Overcharge'].mean():.2f}")
    print(f"Average HHI: {market_data['HHI'].mean():.0f}")
    
    print("\n=== FIRM MARKET SHARES ===")
    firm_shares = firm_data.groupby('Firm')['Market_Share'].first().sort_values(ascending=False)
    for firm, share in firm_shares.items():
        print(f"{firm}: {share:.1%}")
    
    return firm_data, market_data

if __name__ == "__main__":
    firm_data, market_data = main()
