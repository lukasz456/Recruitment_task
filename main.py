import pandas as pd
import operator as op
import re

ops = {
    '+': op.add,
    '-': op.sub,
    '*': op.mul,
}

# schemas for correct column format
COL_RE = re.compile(r"^[A-Za-z_]+$")

# schemas for correct role format
ROLE_RE = re.compile(r"^\s*([A-Za-z_]+)\s*([+\-*])\s*([A-Za-z_]+)\s*$")


def is_valid_col_format(name: str) -> bool:
    return bool(COL_RE.fullmatch(name or ""))


def parse_role(role: str):
    m = ROLE_RE.match(role or "")
    if not m:
        return None
    left, operator, right = m.group(1), m.group(2), m.group(3)
    return left, operator, right


def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    columns_to_validate_format = df.columns.to_list() + [new_column]

    # checking format of df column and new column
    for column in columns_to_validate_format:
        if not isinstance(column, str) or not is_valid_col_format(column):
            return pd.DataFrame()

    # checking proper format and rules for the role
    parsed = parse_role(role)
    if not parsed:
        return pd.DataFrame()
    first_column, operator, second_column = parsed
    operation = ops[operator]

    # checking if columns' names from role are valid with respect to df
    if first_column not in df.columns or second_column not in df.columns:
        return pd.DataFrame()

    # creating of new df (with new column)
    new_df = df.copy()

    for idx, value in new_df[first_column].items():
        result = operation(value, new_df.loc[idx, second_column])
        new_df.loc[idx, new_column] = int(result)
    new_df[new_column] = new_df[new_column].astype(int)
    return new_df

