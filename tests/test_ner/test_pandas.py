"""Tests for pandas integration."""

import unittest

from curies import NamedReference

from ssslm import Match, make_grounder
from ssslm.model import PANDAS_AVAILABLE, LiteralMapping


@unittest.skipUnless(PANDAS_AVAILABLE, reason="This test requires pandas")
class TestPandas(unittest.TestCase):
    """Tests for pandas integration."""

    def test_ground_df(self) -> None:
        """Test grounding a dataframe."""
        import numpy as np
        import pandas as pd
        from pandas.testing import assert_series_equal

        text = "test"
        reference = NamedReference.from_curie("sgd:S000000019", name="YAL021C")
        literal_mappings = [LiteralMapping(reference=reference, text=text)]

        grounder = make_grounder(literal_mappings)

        column = "gene"
        columns = [column]
        rows = [
            (None,),
            ("nope",),
            (text,),
        ]
        df = pd.DataFrame(rows, columns=columns)
        df[column] = df[column].astype("string")

        grounder.ground_df(df, column, target_column="test1")
        assert_series_equal(
            df["test1"],
            pd.Series([np.nan, np.nan, reference.curie], dtype="string", name="test1"),
        )

        grounder.ground_df(df, column, target_column="test2", target_type="curie")
        assert_series_equal(
            df["test2"],
            pd.Series([np.nan, np.nan, reference.curie], dtype="string", name="test2"),
        )

        grounder.ground_df(
            df,
            column,
            target_column="test3",
            target_type="reference",
        )
        assert_series_equal(
            df["test3"],
            pd.Series([None, None, reference], dtype="O", name="test3"),
        )

        grounder.ground_df(
            df,
            column,
            target_column="test4",
            target_type="match",
        )
        assert_series_equal(
            df["test4"],
            pd.Series(
                [None, None, Match(reference=reference, score=5 / 9)], dtype="O", name="test4"
            ),
        )

        with self.assertRaises(KeyError):
            grounder.ground_df(
                df,
                column,
                target_type="nope",
            )
