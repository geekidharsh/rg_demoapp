# import sys
import os
import pandas as pd
from validation import validate_row

def test_valid_row():
    # valid row
    row = pd.Series({
        'first_name': 'John',
        'last_name': 'Doe',
        'dob': '1980-01-01',
        'email': 'john@example.com',
        'zip5': '90210'
    })
    assert validate_row(row) is True

def test_missing_names():
    row = pd.Series({
        'first_name': None,
        'last_name': None,
        'dob': '1990-05-05',
        'email': 'test@example.com',
        'zip5': '12345'
    })
    assert validate_row(row) is False
