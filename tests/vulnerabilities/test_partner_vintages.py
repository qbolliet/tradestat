"""Conversion de nomenclature des lignes partenaires : identité avec l'harmoniseur de BACI.

Table de passage HS2022 -> HS2017 couvrant les trois cas :

- code **stable** : ``854110`` -> ``854110`` ;
- code **scindé** en HS2022 (``854140`` devenu ``854141`` et ``854142``) : la
  conversion descendante est ``n:1``, les valeurs se somment exactement ;
- codes **fusionnés** en HS2022 (``030111`` et ``030119`` devenus ``030110``) :
  la conversion descendante est ``1:n`` ; la table UNSD de conversion désigne un
  seul code ancien (``030111``), qui reçoit la valeur entière, sans ventilation.
"""

from __future__ import annotations

import pandas as pd

from tradestat.trade.processing import HsHarmonizer, harmonize_partner_flows

# Table de passage HS2022 -> HS2017 (feuille « Conversion » : une fonction)
TABLE = pd.DataFrame(
    {
        "source_classification": "HS2022",
        "source_code": ["854110", "854141", "854142", "030110"],
        "target_classification": "HS2017",
        "target_code": ["854110", "854140", "854140", "030111"],
    }
)
CONCORDANCES = {("HS2022", "HS2017"): TABLE}


def test_harmonize_partner_flows_matches_hs_harmonizer_on_baci_like_data() -> None:
    """Même conversion que l'harmoniseur de BACI sur des déclarations Comtrade."""
    df_comtrade = pd.DataFrame(
        {
            "classificationCode": "H6",
            "reporterCode": [251, 251, 251, 276],
            "partnerCode": [156, 156, 842, 156],
            "flowCode": "M",
            "period": "2023",
            "cmdCode": ["854141", "854142", "854141", "854110"],
            "primaryValue": [1.0, 2.0, 4.0, 8.0],
        }
    )
    baci = HsHarmonizer(
        CONCORDANCES, target_vintage="H5", value_cols=("primaryValue",), weight_cols=()
    ).fit_transform(df_comtrade)
    partners = harmonize_partner_flows(
        df_comtrade.drop(columns="classificationCode"),
        source_vintage="HS2022", target_vintage="HS2017", concordances=CONCORDANCES,
        key_columns=["reporterCode", "partnerCode", "flowCode", "period"],
        measure_columns=["primaryValue"], product_col="cmdCode", period_col="period",
    )
    order = ["reporterCode", "partnerCode", "cmdCode"]
    pd.testing.assert_frame_equal(
        baci.drop(columns="classificationCode")[partners.columns].sort_values(order).reset_index(drop=True),
        partners.sort_values(order).reset_index(drop=True),
    )
