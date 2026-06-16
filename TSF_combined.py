import os
import csv
from collections import defaultdict
from pathlib import Path

def consolidate_specs_side_by_side():
    # --- STEP 1: CONFIGURATION ---
    input_folder_path = r"C:\Users\xc900794\Documents\script\TSF_combined" 
    base_dir = Path(__file__).parent
    output_file_path = base_dir / "TSF_COMPILED_VETTEL_REV0013.csv"

    input_dir = Path(input_folder_path)
    if not input_dir.exists():
        print(f"Error: The input folder path {input_folder_path} does not exist.")
        return

    # Structure: { test_num: { file_name: [param, min, max] } }
    master_dict = defaultdict(dict)
    all_files = []
    all_test_numbers = [] # To preserve a general row order

    print("Scanning and consolidating test specification files side-by-side...")

    # --- STEP 2: PARSING AND MAPPING DATA ---
    for file_path in input_dir.glob("*.csv"):
        if file_path.name == output_file_path.name:
            continue
            
        print(f"Reading: {file_path.name}")
        all_files.append(file_path.name)
        header_indices = {}
        inside_data_table = False
        
        with open(file_path, mode='r', encoding='utf-8', errors='ignore') as f:
            reader = csv.reader(f)
            
            for row in reader:
                row = [cell.strip() for cell in row]
                
                if not row or all(cell == '' for cell in row):
                    continue

                # Trigger: Find where the data table starts
                if "TestNumber" in row and "TestParameter" in row:
                    inside_data_table = True
                    header_indices['TestNumber'] = row.index('TestNumber')
                    header_indices['TestParameter'] = row.index('TestParameter')
                    
                    all_mins = [i for i, cell in enumerate(row) if cell == 'Min']
                    all_maxs = [i for i, cell in enumerate(row) if cell == 'Max']
                    
                    if all_mins and all_maxs:
                        header_indices['Min'] = all_mins[0]
                        header_indices['Max'] = all_maxs[0]
                    else:
                        break
                    continue 

                # Stop trigger
                if inside_data_table and any(cell.startswith('#') for cell in row if cell):
                    break

                # Extract data rows
                if inside_data_table:
                    try:
                        test_num = row[header_indices['TestNumber']]
                        test_param = row[header_indices['TestParameter']]
                        min_val = row[header_indices['Min']] if header_indices['Min'] < len(row) else ""
                        max_val = row[header_indices['Max']] if header_indices['Max'] < len(row) else ""
                        
                        if test_num:
                            # Save data to our master nested dictionary
                            master_dict[test_num][file_path.name] = [test_param, min_val, max_val]
                            if test_num not in all_test_numbers:
                                all_test_numbers.append(test_num)
                    except (IndexError, KeyError):
                        continue

    # --- STEP 3: GENERATING HORIZONTAL ROWS ---
    if not all_files:
        print("No CSV files found to process.")
        return

    final_output_rows = []

    # Row 1: Source File Row Headers
    source_file_row = []
    for filename in all_files:
        source_file_row.extend([f"SOURCE FILE: {filename}", "", "", "", ""]) # 4 data slots + 1 empty col separator
    final_output_rows.append(source_file_row)

    # Row 2: Column Headers Row
    headers_row = []
    for _ in all_files:
        headers_row.extend(["TestNumber", "TestParameter", "Min", "Max", ""]) # Column data + empty col separator
    final_output_rows.append(headers_row)

    # Row 3 onwards: Populate Data side-by-side using Test Numbers
    # Optional: Sort test numbers numerically if they are strictly numbers
    try:
        all_test_numbers.sort(key=int)
    except ValueError:
        pass # Keep original order if test numbers contain letters/characters

    for t_num in all_test_numbers:
        current_row = []
        for filename in all_files:
            if filename in master_dict[t_num]:
                # Extract tracked data
                param, min_v, max_v = master_dict[t_num][filename]
                current_row.extend([t_num, param, min_v, max_v, ""]) # Data block + blank separator
            else:
                # If this specific file doesn't have this test number, leave blank spaces
                current_row.extend(["", "", "", "", ""]) 
        final_output_rows.append(current_row)

    # --- STEP 4: WRITE MASTER FILE ---
    with open(output_file_path, mode='w', newline='', encoding='utf-8') as outfile:
        writer = csv.writer(outfile)
        writer.writerows(final_output_rows)
        
    print(f"\nSuccessfully consolidated side-by-side matrix into:\n--> {output_file_path}")

if __name__ == "__main__":
    consolidate_specs_side_by_side()