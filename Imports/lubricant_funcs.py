#functions that make the process run more smoothly and modularly
#cmd line interface
import os.path
import os
import subprocess

#misc
from datetime import datetime
from time import time

#file management
import io
import shutil


import re

def compact_label_name(name):
    newname = ""
    for character in name:
        if character == "," or character == "-":
            break
        else: newname += character
    return newname
def yes_no_to_bool(value):
    if value.upper() == "YES":
        return True
    else:
        return False

def strip_date_zeros(date):
   newdate = ""
   i = -1
   for digit in date:
       i+=1
       if digit == "0" and (i == 0 or i == 3):
           continue
       else: 
           newdate += str(digit)

   return newdate

def convert_between_date_formats(date):
    try:
        date = date.replace('-', '/')
        date = date.replace('.','/')

        try:
            dt = datetime.strptime(date, "%m/%d/%Y")
        except ValueError:
            dt = datetime.strptime(date, "%m/%d/%y")

        return dt.strftime("%m/%d/%Y")

    except:
        
        return date

def skip_value_by_column(column):
    test_columns = [11,14,18,23]
    if column > 23 or (column >= 10 and column not in test_columns):
        return True
    if column in test_columns or column < 10:
        return False
    
def todays_date():
    return datetime.today().strftime('%m-%d-%Y')

def generate_first_four_digits_batch_id(type="R"):
   today = str(todays_date())
   year_digit = today[9]
   month_num = today[0] + today[1]
   first_four_digits = type + year_digit + month_num
   return first_four_digits


from datetime import datetime

def parse_date(value):
    value = str(value).strip()

    formats = (
        "%m/%d/%Y",
        "%m/%d/%y",
        "%m.%d.%Y",
        "%m.%d.%y",
        "%m-%d-%Y",
        "%m-%d-%y",
        "%Y-%m-%d",
        "%m-%d-%Y"
    )

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"Unsupported date format: {value!r}")


def convert_date_to_month_year(date):
    return parse_date(date).strftime("%B %Y").upper()

def month_from_batchID(batchID):
    first_four_digits = batchID[0:4]
    year = "202" + first_four_digits[1]
    month = first_four_digits[2] + first_four_digits[3]

    day = "01"
    date = month + "-" + day + "-" + year
    return convert_date_to_month_year(date)   

def sanitized_to_int(in_string):
    try:
        val = int(in_string)
    except:
        val = 0
    return val


def parse_sheet_rows(
        values,
        header_row=None,
        first_column_name=None,
        header_identifier="INGREDIENT ID"
    ):

        if not values:
            return

        def normalize(value):
            return " ".join(str(value).strip().upper().split())

        # Alternative names for the same columns
        aliases = {
            "INGREDIENT #": "INGREDIENT ID",
            "INGREDIENT CODE": "INGREDIENT ID",
            "ITEM ID": "INGREDIENT ID",
            "COMPONENT ID": "INGREDIENT ID",
            "BATCH #": "BATCH ID",
            "BATCH NUMBER": "BATCH ID",
            "BHA": "BATCH ID",
            "BATCH": "BATCH ID",
            "VENDOR LOT #": "VENDOR'S LOT #",
            "VENDOR LOT NUMBER": "VENDOR'S LOT #",
            "INGREDIENT NAME": "INGREDIENT DESCRIPTION",
            "COMPONENT NAME": "INGREDIENT DESCRIPTION",
            "EXP DATE": "EXPIRATION DATE",
            "EXP. DATE": "EXPIRATION DATE",
            "# OF CONTAINERS": "# OF CTNS",
            "NUMBER OF CONTAINERS": "# OF CTNS",
            "PO NUMBER": "PO #",
            "PREVIOUS LOT": "PREVIOUS LOT?",
            "DATE": "DATE RECEIVED",
            # Finished goods
            "LOT #": "LOT NUMBER",
            "LOT NO.": "LOT NUMBER",
            "PRODUCT ID": "SKU",
            "PRODUCT DESCRIPTION": "PRODUCT NAME",
        }

        def normalize_header(value):
            value = normalize(value)
            return aliases.get(value, value)

        known_headers = {
            normalize_header(header_identifier),
            "BATCH ID",
            "INGREDIENT ID",
            "INGREDIENT DESCRIPTION",
            "VENDOR",
            "VENDOR'S LOT #",
            "EXPIRATION DATE",
            "# OF CTNS",
            "PO #",
            "DATE RECEIVED",
            "PREVIOUS LOT?"
        }

        # Automatically identify the header row
        if header_row is None:

            best_score = 0
            best_row = None

            for i, entry in enumerate(values[:30]):

                normalized_entry = {
                    normalize_header(cell)
                    for cell in entry
                }

                score = len(normalized_entry & known_headers)



                if score > best_score:
                    best_score = score
                    best_row = i

            if best_score < 2:
                raise ValueError(
                    "Could not identify sheet header row"
                )

            header_row = best_row

        headers = [
            normalize_header(header)
            for header in values[header_row]
        ]

        # Handle an unnamed batch ID column
        if first_column_name and headers:
            if not headers[0]:
                headers[0] = normalize_header(first_column_name)

        # Parse all rows following the headers
        for row_number, entry in enumerate(
            values[header_row + 1:],
            start=header_row + 2
        ):

            row_data = {
                header: entry[i] if i < len(entry) else ""
                for i, header in enumerate(headers)
                if header
            }

            yield row_number, row_data
