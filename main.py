"""
Methodology:

First, generating an Aggregate Supply column. 
    agg_quantity = agg_quantity_r-1 + step_quantity.

Second, finding the Market Clearing price.
    market_clearing_P is the step_price at row agg_quantity >= demand

Finally, building the model.

Note: For reusability, I've created all of my tools in the form of input-output
functions.
"""
import pandas as pd
import matplotlib.pyplot as plt

# Load + Clean
df = pd.read_csv('test_data_v2.csv')
df['begin_datetime_utc'] = pd.to_datetime(df['begin_datetime_utc']) # Clean dates
df = df[df['step_quantity'] > 0] # Clean 0 quantity bids

def interval(df: pd.DataFrame, timestamp: str) -> pd.DataFrame:
    """Specify Timestamp Interval (albeit, not relevant for our CSV file)"""
    mask = df["begin_datetime_utc"] == timestamp
    if mask.sum() == 0:
        raise ValueError(f"Timestamp {timestamp} not found in dataset.")
    return df[mask].copy()

def agg_supply(df: pd.DataFrame) -> pd.DataFrame:
    """Generate Aggregate Supply Column"""
    df = df.sort_values("step_price").reset_index(drop=True) # Sort by Price
    df['agg_quantity'] = df["step_quantity"].cumsum() # Aggregate Q Column
    return df

def merit_price(df: pd.DataFrame, demand: int) -> float:
    """Find Market Clearing Price"""
    mask = df["agg_quantity"] >= demand # Sort all rows that meet the demand
    if mask.sum() == 0:
        raise ValueError(
            f"Demand {demand} MWh exceeds total supply "
            f"{df['agg_quantity'].max()} MWh."
        )
    return df[mask].iloc[0]["step_price"] # Pick the first row that meets demand

def graph(df: pd.DataFrame, d_curves: list[int]):
    """Graph Agg_S by D"""
    fig, ax = plt.subplots()

    x = [0] + list(df["agg_quantity"]) # Supply Curves
    y = list(df["step_price"]) + [df["step_price"].iloc[-1]]
    ax.step(x, y, where="post", label="Supply Curve",
                    color="black", linewidth=2)
    
    for demand in d_curves: # Demand Curves
        clearing_price = merit_price(df, demand)
        print(f"D = {demand:,} MWh → Clearing Price = ${clearing_price:.2f}/MWh")
        ax.axvline(x=demand, color="#4daf4a", linestyle='--', 
                   label=f"D = {demand} MWh")
        ax.annotate(
            f'P = ${clearing_price:.2f}',
            xy=(demand, clearing_price),
            xytext=(demand + 500, clearing_price + 60),
            arrowprops=dict(arrowstyle='->', color="black"),
            color="black",
            fontsize=9
        )

    ax.set_xlabel('Quantity (MWh)')
    ax.set_ylabel('Price ($/MWh)')
    ax.set_title('Wholesale Electricity Market')
    ax.legend()
    plt.tight_layout()
    plt.show()

### Call Functions, Generate Outputs & Graph
selected_interval = pd.Timestamp('2018-01-01 07:00:00')
demand_curves = [11000, 10500, 7000]

interval_cleaned_df = interval(df, selected_interval)
agg_supply_df = agg_supply(interval_cleaned_df)
graph(agg_supply_df, demand_curves)