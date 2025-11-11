import pandas as pd

def validate_row(row):
    # check names, must have name
    if pd.isna(row['first_name']) and pd.isna(row['last_name']):
        return False
    try:
        # validate dob -> datetime
        pd.to_datetime(row['dob'])
    except Exception:
        return False
    # must have email
    if pd.isna(row['email']) or str(row['email']).strip() == '':
        return False
    # must have zip code
    if pd.isna(row['zip5']) or str(row['zip5']).strip() == '':
        return False
    return True
