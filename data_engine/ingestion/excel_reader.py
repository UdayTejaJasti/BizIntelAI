from pathlib import Path
import pandas as pd


def read_excel_file(file_path: str) -> dict[str, pd.DataFrame]:
    """
    Read every sheet from an Excel workbook.

    Parameters
    ----------
    file_path : str
        Path to the Excel workbook.

    Returns
    -------
    dict[str, pd.DataFrame]
        Dictionary containing sheet names and DataFrames.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Excel file not found: {path}")

    if path.suffix.lower() not in {".xlsx", ".xlsm"}:
        raise ValueError(
            "Unsupported file type. Please provide an .xlsx or .xlsm file."
        )

    workbook = pd.ExcelFile(path)

    sheets = {
        sheet_name: pd.read_excel(
            workbook,
            sheet_name=sheet_name
        )
        for sheet_name in workbook.sheet_names
    }

    return sheets