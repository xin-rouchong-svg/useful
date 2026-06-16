import csv

input_file = r"C:\Users\xc900794\Documents\script\specset_limit_update_MODULE_SPEC.csv"  # Change this to your actual filename
output_file = 'specset_jsl.txt'

def format_limit(val):
    # Clean up the string
    val = val.strip()

    # Check for the specific large numbers or empty strings
    if val == "-1E+15" or val == "1E+15" or val == "-1E+120" or val == "1E+120" or val == "-1.00E+120" or val == "1.00E+120" or val.strip() == "":
        return "nan"
    try:
        # Check if it's a valid number
        float_val = float(val)
        
        # This returns the value exactly as a string if it's a normal number
        # If the input was "176.5", it returns "176.5"
        return val
        
        # Convert to float and then to scientific notation (e.g., 6e-07)
        #return "{:.2g}".format(float(val))
    except ValueError:
        return "nan"

with open(input_file, mode='r', newline='') as csvfile, open(output_file, mode='w') as outfile:
    # Assuming the first row is TestParameter, LSL, USL
    reader = csv.DictReader(csvfile)

    # 1. Write the Header
    outfile.write('Eval(Eval Expr(\n')
        
    for row in reader:
        name = row['TestParameter']
        lsl = format_limit(row['LSL'])
        usl = format_limit(row['USL'])
        
        # Build the specific string format
        line = f':NAME("{name}") << Set Property("Spec Limits",{{LSL( {lsl} ), USL( {usl} ),Show Limits( 1 )}});\n'
        outfile.write(line)

    # 3. Write the Footer
    outfile.write('));')
        
print(f"Done! Your formatted file is saved as {output_file}")