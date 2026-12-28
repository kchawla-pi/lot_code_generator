"""
In dough details file:

Sheet name -> Snack name
Headers in a sheet -> date fields, ingredients names
Values in last row -> info about currently open ingredients
Values in last row -> Corresponding row number - 1 in ingredients details file


snack name -> ingredient name -> row num + 1 -> Ingredient lot code
Iter & collect lot code for each ingredient for each snack for each date.

"""
import base64
import datetime
import shutil
import zlib
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path

import numpy as np
import pandas as pd

from cli_args import CliArgs

LOT_CODE = "Lot code"


def get_all_snacks_latest_ingredients_lotcodes(dough_details_filepath: Path):
    dough_with_ingredient_details = defaultdict(list)  # type: ignore[var-annotated]
    dough_details = pd.ExcelFile(dough_details_filepath)
    for snack_name in dough_details.sheet_names:
        snack_details = pd.read_excel(dough_details, snack_name, dtype="str")
        if snack_details.empty:
            dough_with_ingredient_details[snack_name] = []
        else:
            for batch_ in snack_details.to_dict("records"):
                dough_with_ingredient_details[snack_name].append(batch_)
    return dough_with_ingredient_details


def strip_to_lower_case(texts):
    return sorted(
        text.strip().lower().replace(" ", "")
            for text in texts if isinstance(text, str)
    )


def generate_lot_code(text_sequence: Iterable[str]) -> int:
    normalized_text = strip_to_lower_case(text_sequence)
    normed_joined = "|".join(normalized_text)
    b64_version = base64.b64encode(normed_joined.encode('utf-8'))
    crced = zlib.crc32(b64_version)
    crced_10_digits = int((str(crced) * 10)[:10])
    return crced_10_digits


def add_or_verify_lot_codes(dough_details_with_lotcodes):
    snacks_lotcodes_normalized = defaultdict(list)
    for snack_name, batches in dough_details_with_lotcodes.items():
        if not batches:
            snacks_lotcodes_normalized[snack_name] = []
        for ingredients_with_lotcodes in batches:
            existing_lotcode = ingredients_with_lotcodes.get(LOT_CODE)
            if not existing_lotcode or existing_lotcode is np.nan :
                # ingredients_with_lotcodes.pop(LOT_CODE)
                lot_code = generate_lot_code(ingredients_with_lotcodes.values())
                ingredients_with_lotcodes[LOT_CODE] = str(lot_code)
            elif existing_lotcode:
                print(f"Lotcode {existing_lotcode} already exists for {ingredients_with_lotcodes}")
                # assert existing_lotcode == str(generate_lot_code(ingredients_with_lotcodes.values()))

            snacks_lotcodes_normalized[snack_name].append(ingredients_with_lotcodes)
    return snacks_lotcodes_normalized


def save_as_excel(dough_details_with_lotcodes, excel_filepath):
    try:
        return _save_as_excel(dough_details_with_lotcodes, excel_filepath)
    except PermissionError:
        print("Permission denied. If open, close the Excel file and try again.")


def _save_as_excel(snacks_lotcodes_normalized, excel_filepath):
    dough_details = {}
    with pd.ExcelWriter(excel_filepath, engine="openpyxl") as excel_writer:
        for snack_name, batches in snacks_lotcodes_normalized.items():
            ingredients_details = pd.DataFrame.from_records(batches)
            dough_details[snack_name] = ingredients_details
            ingredients_details.to_excel(excel_writer, sheet_name=snack_name, index=False)
        return snacks_lotcodes_normalized


def make_backup_filepath(src_filepath: Path):
    backup_dirpath = src_filepath.parent / "backups"
    backup_dirpath.mkdir(exist_ok=True, parents=True)
    src_backup_filepath = src_filepath.with_stem(
            f"{src_filepath.stem} {datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
            )
    return src_backup_filepath


def add_lotcodes(dough_details_filepath: Path, dst_filepath: Path):
    all_snacks_latest_ingredients_lotcodes = get_all_snacks_latest_ingredients_lotcodes(dough_details_filepath)
    snacks_lotcodes_normalized = add_or_verify_lot_codes(all_snacks_latest_ingredients_lotcodes)
    snacks_lotcodes_df = save_as_excel(snacks_lotcodes_normalized, dst_filepath)
    print(f"Added lotcodes to {dough_details_filepath}; saved to {dst_filepath}")
    return snacks_lotcodes_df


def run(src_filepath: Path):
    dough_details_backup_filepath = make_backup_filepath(src_filepath)
    shutil.copy(src_filepath, dough_details_backup_filepath)
    dst_filepath = src_filepath.with_stem(f"{src_filepath.stem} with lot codes")
    snacks_lotcodes_df = add_lotcodes(src_filepath, dst_filepath)
    return snacks_lotcodes_df


def main():
    # dough_details_filepath = Path("Dough details.xlsx")
    # dough_details_filepath = Path("Dough details with ingredient lot codes - 20260923.xlsx")
    dough_details_filepath = CliArgs().filepath
    run(dough_details_filepath)


if __name__ == "__main__":
    main()