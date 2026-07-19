import os
from datetime import datetime
import pandas as pd


def load_datasets():
    """Load the unified CSV datasets from data/raw/."""
    unified_data_path = "data/raw/ethiopia_fi_unified_data.csv"
    reference_codes_path = "data/raw/reference_codes.csv"

    if not os.path.exists(unified_data_path):
        raise FileNotFoundError(
            f"Could not find unified CSV data at '{unified_data_path}'."
        )

    df_unified = pd.read_csv(unified_data_path)
    df_ref = pd.read_csv(reference_codes_path)
    return df_unified, df_ref


def enrich_dataset(df_unified):
    """Programmatically append new observations, events, and impact links

    adhering strictly to the project schema.
    """
    print("\n--- Running Enrichment Phase ---")

    # Capture today's collection date dynamically
    today_str = datetime.today().strftime("%Y-%m-%d")
    collected_by_name = "Milto Workisa"

    new_records = []

    # 1. ENRICHMENT: Additional Observation (Telebirr User Base Scaling)
    new_records.append(
        {
            "record_type": "observation",
            "pillar": "Access and Usage",
            "indicator": "Mobile Money Registered Users",
            "indicator_code": "MM_REG_USERS",
            "value_numeric": 58610000.0,
            "observation_date": "2026-01-01",
            "source_name": "Ethio Telecom Performance Review",
            "source_url": "https://www.stockmarket.et/telebirr-transactions-surpass-6-88-trillion-birr-user-base-reaches-58-6-million/",
            "confidence": "high",
            "category": None,
            "parent_id": None,
            "related_indicator": None,
            "impact_direction": None,
            "impact_magnitude": None,
            "lag_months": None,
            "evidence_basis": None,
            "original_text": "Telebirr's customer base has grown to 58.61 million users, with 4.69 million new customers added in the past six months.",
            "collected_by": collected_by_name,
            "collection_date": today_str,
            "notes": "Critical baseline target tracking how mobile ecosystem reaches previously unbanked populations.",
        }
    )

    # 2. ENRICHMENT: Additional Event (NBE Macroeconomic & Digitization Strategy)
    new_records.append(
        {
            "record_type": "event",
            "pillar": None,  # Rule: Leave pillar empty for events
            "indicator": None,
            "indicator_code": "EV_NBE_STRAT_2026",
            "value_numeric": None,
            "observation_date": "2023-09-01",
            "source_name": "National Bank of Ethiopia",
            "source_url": "https://nbe.gov.et/plan/",
            "confidence": "high",
            "category": "policy",
            "parent_id": "EV_NBE_STRAT_2026",  # Acts as the ID for impact linking
            "related_indicator": None,
            "impact_direction": None,
            "impact_magnitude": None,
            "lag_months": None,
            "evidence_basis": None,
            "original_text": "Strategic Plan built around broadening financial inclusion with digitization and widespread adoption and usage of digital financial services.",
            "collected_by": collected_by_name,
            "collection_date": today_str,
            "notes": "Major regulatory change opening payment infrastructure up to competitive expansion.",
        }
    )

    # 3. ENRICHMENT: Additional Impact Link (Connecting Event to Indicators)
    new_records.append(
        {
            "record_type": "impact_link",
            "pillar": "Access and Usage",
            "indicator": None,
            "indicator_code": None,
            "value_numeric": None,
            "observation_date": None,
            "source_name": "NBE Strategy Impact Projection",
            "source_url": "https://nbe.gov.et/plan/",
            "confidence": "medium",
            "category": None,
            "parent_id": "EV_NBE_STRAT_2026",  # Links explicitly back to the parent policy event
            "related_indicator": "MM_REG_USERS",
            "impact_direction": "positive",
            "impact_magnitude": "high",
            "lag_months": 6,
            "evidence_basis": "Historical policy rollouts in East Africa indicate a multi-month onboarding lag for agent network expansion.",
            "original_text": "Ensure widespread adoption and usage of digital financial services.",
            "collected_by": collected_by_name,
            "collection_date": today_str,
            "notes": "Models downstream growth in adoption caused by policy shifts.",
        }
    )

    # Convert additions to a DataFrame and concat to existing database
    df_additions = pd.DataFrame(new_records)

    # Force identical columns by matching original schemas
    for col in df_unified.columns:
        if col not in df_additions.columns:
            df_additions[col] = None
    df_additions = df_additions[df_unified.columns]

    df_enriched = pd.concat([df_unified, df_additions], ignore_index=True)
    print(f"✓ Appended {len(new_records)} enriched records successfully.")
    return df_enriched


def generate_documentation_log():
    """Generates the mandatory data_enrichment_log.md file documenting the

    modifications.
    """
    log_content = """# Data Enrichment Log

This log documents additions made to the Ethiopia Financial Inclusion dataset for Task 1 forecasting preparation.

### 1. New Observation Record
* **Pillar:** Access and Usage
* **Indicator Code:** `MM_REG_USERS`
* **Value:** 58,610,000.0 (Telebirr Registered Base)
* **Source URL:** [StockMarket.et](https://www.stockmarket.et/telebirr-transactions-surpass-6-88-trillion-birr-user-base-reaches-58-6-million/)
* **Original Text:** *"Telebirr's customer base has grown to 58.61 million users..."*
* **Confidence:** High
* **Collected By:** Milto Workisa
* **Notes:** Serves as a primary metric tracking digital wallet scaling across urban and rural tiers.

### 2. New Event Record
* **Category:** Policy
* **Indicator Code:** `EV_NBE_STRAT_2026`
* **Source URL:** [National Bank of Ethiopia](https://nbe.gov.et/plan/)
* **Original Text:** *"Strategic Plan built around broadening financial inclusion with digitization..."*
* **Confidence:** High
* **Collected By:** Milto Workisa
* **Notes:** Establishes the institutional regulatory foundation driving competitive payments transformation.

### 3. New Impact Link Record
* **Parent ID:** `EV_NBE_STRAT_2026`
* **Related Indicator:** `MM_REG_USERS`
* **Impact Direction:** Positive
* **Impact Magnitude:** High
* **Lag Months:** 6
* **Evidence Basis:** Multi-month infrastructure rollout delays standard across Sub-Saharan Africa integrations.
"""
    log_path = "data_enrichment_log.md"
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(log_content)
    print(f"✓ Successfully generated: {log_path}")


def main():
    try:
        # 1. Read
        df_unified, df_ref = load_datasets()

        # 2. Process & Enrich
        df_enriched = enrich_dataset(df_unified)

        # 3. Save modified dataset over itself in raw or clean folder
        output_path = "data/raw/ethiopia_fi_unified_data.csv"
        df_enriched.to_csv(output_path, index=False)
        print(f"✓ Updated dataset saved back safely to: {output_path}")

        # 4. Write Markdown Documentation
        generate_documentation_log()

        print("\n🎉 Task 1 Data Stage Complete!")

    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")


if __name__ == "__main__":
    main()