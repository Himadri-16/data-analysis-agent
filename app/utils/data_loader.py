import pandas as pd
import os

def load_dataset(file_path: str) -> pd.DataFrame:
    """
    Loads a CSV or Excel file into a pandas DataFrame.
    Raises a clear error for unsupported file types.
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == '.csv':
        df = pd.read_csv(file_path)
    elif ext in ('.xls', '.xlsx'):
        df = pd.read_excel(file_path)
    else: 
        raise ValueError(f"Unsupported file type: {ext}. Please provide a CSV or Excel file.")
    
    return df

def build_schema_description(df: pd.DataFrame, sample_rows: int = 5) -> str:
    num_rows, num_cols = df.shape

    column_lines = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        missing = df[col].isnull().sum()
        column_lines.append(f"  - {col} (type: {dtype}, missing values: {missing})")

    columns_text = "\n".join(column_lines)

    sample_text = df.head(sample_rows).to_string(index=False)

    schema_description = f"""Dataset shape: {num_rows} rows, {num_cols} columns
 
Columns:
{columns_text}
 
Sample rows:
{sample_text}
"""
    return schema_description