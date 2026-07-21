import numpy as np
import pandas as pd

def build_association_matrix(df_impact_links, df_events):
    """
    Joins events with impact links and pivots into an Event-Indicator Matrix.
    """
    df_joined = pd.merge(
        df_impact_links,
        df_events,
        left_on='parent_id',
        right_on='event_id',
        how='inner'
    )
    
    matrix = df_joined.pivot_table(
        index=['event_id', 'event_name'],
        columns='indicator_code',
        values='magnitude_pct',
        aggfunc='sum',
        fill_value=0.0
    )
    return df_joined, matrix

def logistic_diffusion(t_months, launch_month, magnitude, lag_months, k=0.15):
    """
    Computes S-curve (Logit) adoption for an event over time.
    """
    time_delta = t_months - launch_month
    if time_delta < 0:
        return 0.0
    return magnitude / (1.0 + np.exp(-k * (time_delta - lag_months)))

def multi_event_synergy(impact_series_list, max_cap=100.0):
    """
    Combines multiple event impacts with diminishing marginal returns.
    """
    combined = np.zeros(len(impact_series_list[0]))
    for t in range(len(combined)):
        product_term = 1.0
        for impact in impact_series_list:
            imp_val = impact[t]
            product_term *= (1.0 - (imp_val / max_cap))
        combined[t] = max_cap * (1.0 - product_term)
    return combined