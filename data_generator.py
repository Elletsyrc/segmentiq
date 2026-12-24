"""Creates customers_1000.xlsx: synthetic shoppers for segmentation."""
from pathlib import Path
import numpy as np
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

DATA_FILE = Path(__file__).with_name("customers_1000.xlsx")
COLUMNS = ["Age", "Annual Income (PHP thousands)", "Spending Score (1-100)",
           "Purchases per Year", "Average Basket (PHP)", "Online Share (%)",
           "Days Since Last Purchase"]
# Hidden shopper types: (count, means, standard deviations)
PROFILES = [
    (220, [24, 260, 74, 38, 650, 75, 12], [3, 60, 9, 7, 160, 9, 6]),
    (200, [34, 1100, 82, 30, 3200, 60, 15], [5, 160, 8, 6, 500, 10, 7]),
    (180, [48, 1050, 24, 9, 2800, 30, 70], [7, 170, 8, 3, 500, 10, 22]),
    (230, [38, 520, 48, 20, 1300, 45, 35], [8, 100, 8, 5, 280, 11, 14]),
    (170, [58, 300, 28, 14, 700, 12, 48], [6, 70, 9, 4, 180, 6, 18]),
]
LOW = [18, 120, 1, 1, 150, 0, 1]
HIGH = [75, 1800, 100, 70, 6000, 100, 180]


def generate(path=DATA_FILE, seed=42):
    rng = np.random.default_rng(seed)
    rows = np.vstack([rng.normal(mean, sd, (n, len(COLUMNS))) for n, mean, sd in PROFILES])
    df = pd.DataFrame(np.clip(rows, LOW, HIGH).round().astype(int), columns=COLUMNS)
    df = df.sample(frac=1, random_state=seed).reset_index(drop=True)
    df.insert(0, "Gender", rng.choice(["Female", "Male"], len(df), p=[0.54, 0.46]))
    df.insert(0, "Customer ID", [f"C{i:04d}" for i in range(1, len(df) + 1)])
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Customers")
        sheet = writer.sheets["Customers"]
        for row in sheet.iter_rows():
            for cell in row:
                cell.font = Font(name="Arial", bold=cell.row == 1,
                                 color="FFFFFF" if cell.row == 1 else "000000")
        for cell in sheet[1]:
            cell.fill = PatternFill("solid", fgColor="2E5339")
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            sheet.column_dimensions[cell.column_letter].width = 18
        sheet.freeze_panes = "B2"
        sheet.auto_filter.ref = sheet.dimensions
    return df


if __name__ == "__main__":
    print(f"Saved {len(generate())} customers to {DATA_FILE}")
