import csv
import os
from datetime import datetime
import pandas as pd

from LLM_mapping import map_headers_with_llm

def read_headers_from_file(file_path):
    """
    Read and extract headers from a CSV file.
    
    Args:
        file_path (str): Path to the CSV file
        
    Returns:
        list: Array of header names from the CSV file
    """
    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file)
            headers = next(reader)
            return headers
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return []
    except Exception as e:
        print(f"Error reading file: {str(e)}")
        return []


def reorder_csv_by_headers(input_csv_path, output_csv_path, required_header_sequence, column_mapping=None):
    """
    Reorders CSV columns based on required header sequence.

    Parameters:
        input_csv_path (str): Path to input CSV
        output_csv_path (str): Path to save reordered CSV
        required_header_sequence (list): Desired header order
        column_mapping (dict): Optional dictionary to rename columns {old_name: new_name}
    """

    # Read CSV
    df = pd.read_csv(input_csv_path)

    # Rename columns if mapping provided
    if column_mapping:
        df.rename(columns=column_mapping, inplace=True)

    # Validate headers
    input_headers = list(df.columns)

    # Add missing headers with empty values
    for header in required_header_sequence:
        if header not in input_headers:
            df[header] = ""

    # Reorder columns
    df = df[required_header_sequence]

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)

    # Save output
    df.to_csv(output_csv_path, index=False)

    print(f"✅ CSV reordered and saved to: {output_csv_path}")


def process_file_headers(input_csv_path, output_csv_path, required_headers):
    """
    Process the CSV file: map headers (using LLM if needed) and reorder.
    """
    headers = read_headers_from_file(input_csv_path)
    print("\nHeaders required:",required_headers)
    print("\nHeaders extracted:", headers)
    
    rename_mapping = {}

    # Check if all required headers are present in input headers
    if set(required_headers).issubset(set(headers)):
        print("\nAll required headers present. Skipping LLM mapping.")
    else:
        print("\nmapping started:", datetime.now())
        mapped_headers = map_headers_with_llm(required_headers, headers)
        print("\nmapping completed:", datetime.now())
        print("\nMapped Headers:", mapped_headers)
        
        for mapping in mapped_headers:
            print(f"\n{mapping['mapping']} <-- {mapping['input']}")
            if mapping['input']:
                rename_mapping[mapping['input']] = mapping['mapping']

    reorder_csv_by_headers(input_csv_path, output_csv_path, required_headers, rename_mapping)


# Example usage
if __name__ == "__main__":
    # Test the function
    file_name = "data5.csv"
    file_path = os.path.join("files/input_files", file_name)
    input_csv_path = file_path
    
    required_headers = []
    with open("files/headers.text", mode='r', encoding='utf-8') as file:
        required_headers = file.read().strip().split(',')
        required_headers = list(map(lambda x: x[1:-1], required_headers))  # Remove extra " characters
    
    output_csv_path = os.path.join("files/output_files", f"mapped_{file_name}")
    
    process_file_headers(input_csv_path, output_csv_path, required_headers)
