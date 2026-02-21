import pandas as pd
import operator as op
import re

ops = {
    '+': op.add,
    '-': op.sub,
    '*': op.mul,
    # '/': op.truediv
}

COL_RE = re.compile(r"^[A-Za-z_]+$")


def is_valid_col_name(name: str, df: pd.DataFrame, new_column: str) -> bool:
    if name in df.columns.to_list() or name == new_column:
        return bool(COL_RE.fullmatch(name or ""))


def parse_role(role: str):
    for letter in role:
        if letter in ops:
            left, right = role.split(letter)
            return left.strip(), letter, right.strip()


def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    first_column, operator, second_column = parse_role(role)
    columns_to_validate = df.columns.to_list() + [first_column, second_column, new_column]
    for column_name in columns_to_validate:
        if not is_valid_col_name(column_name, df, new_column):
            return pd.DataFrame([])
    operation = ops[operator]
    for i, value in enumerate(df[first_column]):
        result = operation(value, df.loc[i, second_column])
        df.loc[i, new_column] = int(result)
    df[new_column] = df[new_column].astype(int)
    return df


def test_sum_of_two_columns():
    df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
    df_expected = pd.DataFrame([[1, 1, 2]] * 2, columns=["label_one", "label_two", "label_three"])
    df_result = add_virtual_column(df, "label_one+label_two", "label_three")
    assert df_result.equals(
        df_expected), f"The function should sum the columns: label_one and label_two.\n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"


def test_empty_result_when_invalid_rules():
    df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
    df_result = add_virtual_column(df, "label&one + label_two", "label_three")
    assert df_result.empty, f"Should return an empty df when the role have invalid character: '&'.\n\nResult:\n\n{df_result}\n\nExpected:\n\nEmpty df"
    df_result = add_virtual_column(df, "label_five + label_two", "label_three")
    assert df_result.empty, f"Should return an empty df when the role have a column which isn't in the df: " \
                            f"'label_five'.\n\nResult:\n\n{df_result}\n\nExpected:\n\nEmpty df"


test_sum_of_two_columns()
test_empty_result_when_invalid_rules()
