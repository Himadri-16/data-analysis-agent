import io
import contextlib
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SAFE_BUILTINS = {
    "print": print,
    "len": len,
    "range": range,
    "sum": sum,
    "min": min,
    "max": max,
    "sorted": sorted,
    "list": list,
    "dict": dict,
    "str": str,
    "int": int,
    "float": float,
    "round": round,
    "enumerate": enumerate,
    "zip": zip,
    "abs": abs
}

def run_code(code:str, df: pd.DataFrame) -> dict:
    safe_globals = {
        "__builtins__": SAFE_BUILTINS,
        "pd": pd,
        "plt": plt,
        "df": df
    }

    output_buffers = io.StringIO()

    try:
        with contextlib.redirect_stdout(output_buffers):
            exec(code, safe_globals)

        captured = output_buffers.getvalue().strip()

        if not captured:
            captured = "(Code ran successfully but printed no output. " \
                       "Make sure to use print() to show results.)"

        return {"success": True, "output": captured}

    except Exception as e:

        return {"success": False, "output": f"Error: {type(e).__name__}: {str(e)}"}