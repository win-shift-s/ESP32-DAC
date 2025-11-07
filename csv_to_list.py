import csv
import sys
import os

def convert_csv_to_c_array():
    """
    Reads a column from a CSV file, scales it to an 8-bit range (0-255),
    and formats it as a C array for the ESP32 DAC.
    """

    # Get CSV file path
    while True:
        csv_path = input("Enter the path to your CSV file: ").strip()
        if csv_path[0] == '"':
            csv_path = csv_path[1:-1]
        if os.path.isfile(csv_path):
            break
        print(f"Error: File not found at '{csv_path}'.")

    # Get column name to read
    try:
        with open(csv_path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            if not headers:
                print("Error: CSV file is empty or not valid.")
                sys.exit()
    except Exception as e:
        print(f"Error reading CSV headers: {e}")
        sys.exit()

    while True:
        print(f"\nAvailable columns: {', '.join(headers)}")
        column_name = input("Enter the exact name/index of the column to read: ").strip()
        try:
            column_index = int(column_name)
            column_name = headers[column_index]
        finally:
            if column_name in headers:
                break
            print(f"Error: Column '{column_name}' not found.")

    # Get input value range for scaling
    min_input_val = 0.0
    max_input_val = 0.0
    while True:
        try:
            min_input_str = input(f"\nWhat is the minimum possible value in '{column_name}'? (e.g. Intensity VII = -3.334261)\n").strip()
            if min_input_str == 'min':
                min_input_val = -3.334261
            else:
                min_input_val = float(min_input_str)
            break
        except ValueError:
            print("Error: Invalid number.")

    while True:
        try:
            max_input_str = input(f"\nWhat is the maximum possible value in '{column_name}'? (e.g. Intensity VII = 3.334261)\n").strip()
            if max_input_str == 'max':
                max_input_val = 3.334261
            else:
                max_input_val = float(max_input_str)
            if max_input_val <= min_input_val:
                print(f"Error: Maximum value ({max_input_val}) must be greater than the minimum value ({min_input_val}).")
            else:
                break
        except ValueError:
            print("Error: Invalid number.")

    # Read data and scale
    scaled_values = []
    input_range = max_input_val - min_input_val

    try:
        with open(csv_path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                try:
                    raw_val = float(row[column_name])

                    normalized_val = (raw_val - min_input_val) / input_range
                    scaled_val = normalized_val * 255.0

                    final_val = max(0, min(255, int(round(scaled_val))))
                    scaled_values.append(final_val)

                except ValueError:
                    print(f"Warning: Skipping non-numeric value in row {i+2}: '{row[column_name]}'")
                except TypeError:
                    print(f"Warning: Skipping empty value in row {i+2}")

    except Exception as e:
        print(f"An error occurred while processing the file: {e}")
        sys.exit()

    if not scaled_values:
        print("Error: No valid numeric data was found in the specified column.")
        sys.exit()

    # Format the C array string
    output_path = "main/input.h"

    output_string = f"/* Generated from CSV file: {os.path.basename(csv_path)}, Column: {column_name} */\n"
    output_string += f"/* Scaled from range: {min_input_val} to {max_input_val} */\n\n"

    output_string += "#include <stdio.h>\n\n"

    output_string += "static const uint8_t dac_value_list[] = {\n    "

    vals_per_line = 10
    for i, val in enumerate(scaled_values):
        output_string += f"{val}"

        # Add comma and spacing
        if i < len(scaled_values) - 1:
            output_string += ", "

        # Add a new line every 10 values
        if (i + 1) % vals_per_line == 0 and i < len(scaled_values) - 1:
            output_string += "\n    "

    output_string += "\n};\n"
    output_string += f"static const int dac_list_length = {len(scaled_values)};"

    # Write the string to the input.h file
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output_string)
        print(f"\nFile 'input.h' created successfully.")
    except Exception as e:
        print(f"\nError: Could not write to file 'input.h': {e}")

if __name__ == "__main__":
    try:
        convert_csv_to_c_array()
    except KeyboardInterrupt:
        print("\nConversion cancelled by user.")
        sys.exit()
