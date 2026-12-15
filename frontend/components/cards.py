from collections.abc import Sequence
from typing import Any

import streamlit as st

TABLE_ROW_HEIGHT = 40
MAX_VISIBLE_ROWS = 5


def metric_cards(items: Sequence[tuple[str, str | int | float]]) -> None:
    columns = st.columns(len(items))
    for column, (label, value) in zip(columns, items):
        column.metric(label, value)


def records_table(records: list[dict[str, Any]]) -> None:
    if records:
        height = (
            "auto"
            if len(records) <= MAX_VISIBLE_ROWS
            else TABLE_ROW_HEIGHT * (MAX_VISIBLE_ROWS + 1)
        )
        st.dataframe(
            records,
            width="stretch",
            height=height,
            row_height=TABLE_ROW_HEIGHT,
            hide_index=True,
        )
