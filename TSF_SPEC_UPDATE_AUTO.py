import csv
from pathlib import Path

def get_valid_file_path(prompt_message):
    """
    Prompts the user for a file path, cleans up copy-pasted quotes,
    and ensures the file actually exists before returning it.
    """
    while True:
        # Get input and strip whitespace as well as any single or double quotes
        user_input = input(prompt_message).strip().strip('"\'')
        
        if not user_input:
            print("Input cannot be empty. Please try again.")
            continue
            
        path_obj = Path(user_input)
        
        # Verify the file actually exists on the computer
        if path_obj.is_file():
            return path_obj
        else:
            print(f"Error: Could not find file at '{path_obj}'. Please check the path and try again.\n")

def update_all_matching_specification_limits():
    # --- STEP 1: DYNAMIC CONFIGURATION VIA USER INPUT ---
    print("=== TSF Specification Limit Updater ===")
    print("Please provide the full file paths when prompted.\n")
    
    # Get paths dynamically from the user
    spec_file_path = get_valid_file_path("Enter the path to the ORIGINAL spec file (e.g., C:\\Users\\xc900794\\Documents\\script\\TSF_SPEC_UPDATE\\AFEM-8288-AP1-QA-RF1_DVT_F1A_TSF_Rev0013.csv ):")
    update_file_path = get_valid_file_path("Enter the path to the UPDATE definitions file (e.g., C:\\Users\\xc900794\\Documents\\script\\TSF_SPEC_UPDATE\\tsf_spec_update_MODULE_SPEC.csv ):")

    # DYNAMIC NAMING: 
    # This automatically grabs "Original_Spec.csv", adds "_" to make it "_Original_Spec.csv",
    # and keeps it in the same folder.
    output_file_path = spec_file_path.parent / f"_{spec_file_path.name}"

    # --- STEP 2: LOAD BOTH ORIGINAL AND UPDATED LIMITS ---
    updates_map = {}
    
    print("\nReading update definitions and target values...")
    with open(update_file_path, mode='r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        header = [cell.strip() for cell in next(reader)]
        
        param_idx = header.index("TestParameter")
        ori_lsl_idx = header.index("ori_LSL")
        ori_usl_idx = header.index("ori_USL")
        updated_lsl_idx = header.index("updated_LSL")
        updated_usl_idx = header.index("updated_USL")
        
        for row in reader:
            row = [cell.strip() for cell in row]
            if not row or all(cell == '' for cell in row):
                continue
            
            param_name = row[param_idx]
            updates_map[param_name] = {
                'ori_LSL': row[ori_lsl_idx],
                'updated_LSL': row[updated_lsl_idx],
                'ori_USL': row[ori_usl_idx],
                'updated_USL': row[updated_usl_idx]
            }

    # --- STEP 3: SCAN AND REMAP ALL MATCHING COLUMNS ---
    print("Applying smart updates to all matching columns...")
    updated_rows = []
    inside_data_table = False
    header_indices = {'TestParameter': None, 'Min': [], 'Max': []}

    with open(spec_file_path, mode='r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        
        for row in reader:
            clean_row = [cell.strip() for cell in row]
            
            if "TestNumber" in clean_row and "TestParameter" in clean_row:
                inside_data_table = True
                header_indices['TestParameter'] = clean_row.index('TestParameter')
                header_indices['Min'] = [i for i, cell in enumerate(clean_row) if cell == 'Min']
                header_indices['Max'] = [i for i, cell in enumerate(clean_row) if cell == 'Max']
                
                updated_rows.append(row)
                continue

            if inside_data_table and any(cell.startswith('#') for cell in clean_row if cell):
                inside_data_table = False

            if inside_data_table and clean_row:
                try:
                    param_name = clean_row[header_indices['TestParameter']]
                    
                    if param_name in updates_map:
                        limits = updates_map[param_name]
                        
                        for min_col_idx in header_indices['Min']:
                            if min_col_idx < len(row):
                                current_value = row[min_col_idx].strip()
                                if current_value == limits['ori_LSL']:
                                    row[min_col_idx] = limits['updated_LSL']
                        
                        for max_col_idx in header_indices['Max']:
                            if max_col_idx < len(row):
                                current_value = row[max_col_idx].strip()
                                if current_value == limits['ori_USL']:
                                    row[max_col_idx] = limits['updated_USL']
                                    
                except (IndexError, KeyError):
                    pass

            updated_rows.append(row)

    # --- STEP 4: SAVE OUTPUT ---
    with open(output_file_path, mode='w', newline='', encoding='utf-8') as outfile:
        writer = csv.writer(outfile)
        writer.writerows(updated_rows)

    print(f"\nSuccess! Output saved to the same directory as original file:\n--> {output_file_path}")

if __name__ == "__main__":
    update_all_matching_specification_limits()