import os
import zipfile
from pathlib import Path

def extract_and_compile():
    # --- STEP 1: CONFIGURATION ---
    input_folder_path = r"C:\Users\xc900794\Documents\TEMP\Rev020" ##need to change the input folder
    base_dir = Path(__file__).parent
    csv_output = base_dir / "o_extracted_csvs"
    summary_output = base_dir / "o_extracted_summaries"
    compiled_file_path = base_dir / "o_Final_Compiled_Summary.txt"

    for folder in [csv_output, summary_output]:
        folder.mkdir(exist_ok=True)

    input_dir = Path(input_folder_path)
    if not input_dir.exists():
        print(f"Error: Path {input_folder_path} not found.")
        return

    # --- STEP 2: EXTRACTION ---
    print("Step 1: Extracting files from Zips...")
    for item in input_dir.iterdir():
        if item.is_file() and item.suffix.lower() == '.zip':
            try:
                with zipfile.ZipFile(item, 'r') as zip_ref:
                    for member in zip_ref.namelist():
                        if member.lower().endswith('.csv'):
                            filename = Path(member).name
                            with zip_ref.open(member) as s, open(csv_output/filename, "wb") as t:
                                t.write(s.read())
                        elif "summary" in member.lower() and member.lower().endswith('.txt'):
                            filename = Path(member).name
                            with zip_ref.open(member) as s, open(summary_output/filename, "wb") as t:
                                t.write(s.read())
            except zipfile.BadZipFile:
                print(f"  Skipping bad zip: {item.name}")

    # --- STEP 3: COMPILATION ---
    print("Step 2: Compiling data from text files...")
    all_summaries = list(summary_output.glob("*.txt"))
    
    with open(compiled_file_path, "w", encoding="utf-8") as outfile:
        for txt_file in all_summaries:
            outfile.write(f"{'='*80}\n")
            outfile.write(f"SOURCE FILE: {txt_file.name}\n")
            outfile.write(f"{'='*80}\n\n")

            with open(txt_file, "r") as f:
                lines = f.readlines()

            capture_bin = False
            capture_fail = False

            for line in lines:
                # Part A: Capture Header Info
                header_keywords = ["Raw Result File Path:", "Spec Name:", "Condition Name:", 
                                   "Correlation Name:", "Lot Setup Time:", "Lot Start Time:", 
                                   "Device Name:", "Lot ID:", "Tester Node Name:", "Host IP Address:"]
                if any(line.startswith(k) for k in header_keywords):
                    outfile.write(line)

                # Part B: Software Bin Summary until end of Hardware Bin Summary
                if "Software Bin Summary:" in line:
                    capture_bin = True
                    outfile.write("\n") # Space before section
                
                if capture_bin:
                    outfile.write(line)
                    # We stop after Hardware Bin Summary section finishes (usually hits 'Test Result Summary')
                    if "Hardware Bin Summary:" not in line and "Test Result Summary:" in line:
                        capture_bin = False

                # Part C: Top 25 failure mode until the end
                if "Top 25 failure mode" in line:
                    capture_fail = True
                    outfile.write("\n")
                
                if capture_fail:
                    outfile.write(line)

            outfile.write("\n\n") # Double space between files

    print(f"Success! Compiled report saved to: {compiled_file_path}")

if __name__ == "__main__":
    extract_and_compile()