"""Check a consumption CSV with Great Expectations before it goes to the database."""

import sys

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd


def check_data(df):
    """Run the checks on a dataframe. Returns True if all of them pass."""
    context = gx.get_context(mode="ephemeral")
    source = context.data_sources.add_pandas("source")
    asset = source.add_dataframe_asset("consumption")
    batch_definition = asset.add_batch_definition_whole_dataframe("whole")
    batch = batch_definition.get_batch(batch_parameters={"dataframe": df})

    checks = [
        # every row needs a time and a value
        gxe.ExpectColumnValuesToNotBeNull(column="date_heure"),
        gxe.ExpectColumnValuesToNotBeNull(column="consommation"),
        # one row per half hour, so no duplicate times
        gxe.ExpectColumnValuesToBeUnique(column="date_heure"),
        # French demand is roughly 30,000 to 90,000 MW, anything else is suspicious
        gxe.ExpectColumnValuesToBeBetween(
            column="consommation", min_value=20000, max_value=100000
        ),
    ]

    all_ok = True
    for check in checks:
        result = batch.validate(check)
        print(check.__class__.__name__, check.column, "->", result.success)
        all_ok = all_ok and result.success
    return all_ok


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "app/data/history.csv"
    df = pd.read_csv(path)
    ok = check_data(df)
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    sys.exit(0 if ok else 1)
