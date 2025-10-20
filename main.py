###############  Start of Import Packages   ###########################################
from find_itinerary import find_best_itinerary 
from flask import Flask, render_template, request, flash, redirect, url_for
from datetime import datetime
import os
import json
import glob
import shutil
import webbrowser
import threading 
###############  End of Import Packages   ###########################################

################################# Start of global definition and declaration ###################
app = Flask(__name__)
app.secret_key = "supersecretkey"  # Needed for flash messages

# Define the directory where test cases will be stored
testcase_directory = 'testcases'  

# Ensure the directory exists (create it if it doesn't)
os.makedirs(testcase_directory, exist_ok=True)

#define modes of valid transport type 
valid_transport_types = {"by-sea","airborne"} 

################################# End of global definition and declaration ###################

def save_valid_testcases_to_json(valid_cases, json_filepath):
    """
    Save the valid test cases into a JSON file.

    Args:
        valid_cases (list or dict): A list or dictionary of valid test cases to save.
        json_filepath (str): The path where the JSON file should be saved.

    Returns:
        None

    Raises:
        IOError: If the file cannot be written.
        TypeError: If valid_cases contains non-serializable objects.
    """
    try:
       with open(json_filepath, 'w') as f:
           json.dump(valid_cases, f, separators=(',', ':'))

    except (IOError,TypeError) as e:
        print(f"Error saving testcases to JSON:{e}")
       

def convert_tuples_to_lists(data):    
    """
    Convert all tuples inside nested lists/dictionaries to lists for JSON compatibility.

    This function modifies a list of dictionaries, where each dictionary contains
    a 'data' key with a list of lists of tuples. Tuples are converted to lists to 
    ensure the data can be serialized into JSON format.

    Args:
        data (list): A list of dictionaries, each with a 'data' key mapping to 
                     a list of lists of tuples.

    Returns:
        list: The modified data structure with all tuples replaced by lists.

    Example:
        Input:
            [{'data': [[(0, 'by-sea'), (1, 'airborne')]]}]
        Output:
            [{'data': [[[0, 'by-sea'], [1, 'airborne']]]}]
    """
    for file_data in data:
        new_data = []
        for customer_list in file_data['data']:
            new_customer_list = [list(t) for t in customer_list]  # Convert tuple to list
            new_data.append(new_customer_list)
        file_data['data'] = new_data
    return data

    for file_data in data:
        new_data = []
        for customer_list in file_data['data']:
            new_customer_list = [list(t) for t in customer_list]  # convert tuple to list
            new_data.append(new_customer_list)
        file_data['data'] = new_data
    return data


def validate_preferences(preferences):
    """
    Validate customer preferences from a multi-line string input.

    Each line should contain a comma-separated list of hop and transport type pairs,
    e.g., "0 by-sea, 2 airborne". This function parses the input and ensures that
    each entry is correctly formatted.

    Args:
        preferences (str): Multi-line string input where each line corresponds to 
                           one customer's preferred hops and transport modes.

    Returns:
        tuple:
            - customer_data (list): A list of lists, where each sublist contains
              (hop, transport) tuples as strings.
            - errors (list): A list of strings describing any malformed input lines.

    Example:
        Input:
            "0 by-sea, 2 airborne\n1 by-sea"
        Output:
            ([[(‘0’, ‘by-sea’), (‘2’, ‘airborne’)], [(‘1’, ‘by-sea’)]], [])
    """

    customer_data = []
    errors = []
    for line_number, line in enumerate(preferences.strip().split('\n'), start=1):
        line = line.strip()
        if line:
            try:
                # Split line by commas, then each part into a (hop, transport) tuple
                parsed_line = [tuple(part.strip().split()) for part in line.split(',')]
                
                # Validate each pair has exactly two components
                if all(len(pair) == 2 for pair in parsed_line):
                    customer_data.append(parsed_line)
                else:
                    errors.append(f"Line {line_number}: Invalid format in '{line}'")
            except Exception:
                errors.append(f"Line {line_number}: Parsing error in '{line}'")

    return customer_data, errors


def load_inputs_from_folder(input_folder=None):
    """
    Load and validate customer preference input files from a folder.

    This function reads all `.txt` files in the given input folder (default: ./testcases),
    extracts and validates hop count and customer preferences, and returns a list of
    valid test case sets. Valid inputs are also saved to a JSON file for future processing.

    Args:
        input_folder (str, optional): Path to the folder containing .txt test case files.
                                      If not provided, defaults to a 'testcases' folder
                                      in the current working directory.

    Returns:
        tuple:
            - valid_file_details (list): List of validated input sets from the folder.
            - json_file_path (str): Path to the JSON file where valid sets are saved.

    Example Return:
        [
            {
                "filename": "testcase1.txt",
                "hops": 6,
                "customers": 3,
                "data": [
                    [(0, "by-sea"), (2, "airborne")],
                    [(1, "by-sea")],
                    ...
                ]
            },
            ...
        ], "path/to/valid_testcases.json"
    """
    if input_folder is None:
        current_dir = os.getcwd()
        input_folder = os.path.join(current_dir, "testcases")

    pattern = os.path.join(input_folder, "*.txt")
    testcase_files = sorted(glob.glob(pattern))

    flash_messages = []
    valid_file_count = 0
    invalid_file_count = 0
    valid_file_details = []
    total_files = len(testcase_files)  # Total number of files in the folder
    if not testcase_files:
        flash(f"No testcase files found in: {input_folder}", "danger")
        return valid_file_details

    for file_path in testcase_files:
        print("\n================================================")
        print(f"📄 Reading file: {os.path.basename(file_path)}")
        try:
            with open(file_path, 'r') as file:
                lines = [line.strip() for line in file if line.strip()]

            if len(lines) < 2:
                flash(f"\n❌ Invalid file format (need at least 2 lines: no of Hop & no of customers)","info")
                invalid_file_count += 1
                continue

            no_of_hops = int(lines[0])
            no_of_customers = int(lines[1])

            if len(lines) < 2 + no_of_customers:
                flash(f"❌ Expected {no_of_customers} input sets, but found only {len(lines) - 2}.","info")
                invalid_file_count += 1
                continue

            customer_sets = []
            for each in range(no_of_customers):
                raw_line = lines[2 + each]
                if not raw_line.strip():
                    flash(f"Customer {each + 1} has no hop entries.","danger")
                    customer_sets.append([])
                    continue
                try:
                    pairs = [tuple(part.strip().split()) for part in raw_line.split(',')]
                    customer_data = []
                    for hop_str, transport in pairs:
                        hop = int(hop_str)
                        customer_data.append((hop, transport))
                    customer_sets.append(customer_data)
                except Exception as e:
                    flash(f"Parsing error in customer {each + 1}: {e}","danger")
                    customer_sets.append([])

            file_valid = True
            for i, dataset in enumerate(customer_sets, start=1):
                if not dataset:
                    flash(f"   ❌ Skipping customer {i}: invalid or empty data.","info")
                    file_valid = False
                    continue 
                errors = []
                hop_set = set()
                airborne_count = 0 
                for hop, transport in dataset:
                    if not (0 <= hop < no_of_hops):
                        errors.append(f"   ❌ Hop {hop} out of range (0 to {no_of_hops - 1})")
                        flash(f"   ❌ Hop {hop} out of range (0 to {no_of_hops - 1})","danger")
                    if hop in hop_set:
                        errors.append(f"   ❌ Duplicate hop {hop} for customer: {i}")
                        flash(f"   ❌ Duplicate hop {hop} for customer: {i}","danger")
                    else:
                        hop_set.add(hop)

                    if transport not in valid_transport_types:
                        errors.append(f"   ❌ Invalid transport type '{transport}' for customer:{i} | Must be 'by-sea' or 'airborne'")
                        flash(f"   ❌ Invalid transport type '{transport}' for customer:{i} | Must be 'by-sea' or 'airborne'","danger")

                    if transport == "airborne":
                        airborne_count += 1

                if airborne_count > 1:
                    errors.append(f"   ❌ Customer {i} uses 'airborne' more than once")
                    flash(f"   ❌ Customer {i} uses 'airborne' more than once","danger")


                if errors:
                    flash(f"⚠  Customer {i} has issues:","danger","info")
                    for err in errors:
                        print(err)
                    file_valid = False

            if file_valid:
                valid_file_count += 1
                valid_file_details.append({
                    'filename': os.path.basename(file_path),
                    'hops': no_of_hops,
                    'customers': no_of_customers,
                    'data': customer_sets
                })
                print(f"✅ File '{os.path.basename(file_path)}' is a valid input set ✅")

            else:
                invalid_file_count += 1

        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            invalid_file_count += 1

    print("================================================")
    flash(f"Total files processed: {total_files} <br> ✅ {valid_file_count} valid input file(s) out of {total_files} files. ","info")   
    if invalid_file_count > 0:
        flash(f"❌ {invalid_file_count} invalid file(s). Please correct the input data!", "info")

    # Saving the valid test cases to JSON format
    json_file_path = os.path.join(input_folder, "valid_testcases.json")
    valid_file_details = convert_tuples_to_lists(valid_file_details)
    save_valid_testcases_to_json(valid_file_details, json_file_path)
    flash(f"✅ Valid testcases are saved to \n {json_file_path}", "info")   
    return valid_file_details,json_file_path


def process_and_copy_files(files):
    """
    Process uploaded files, validate them as .txt, and copy to the 'testcases' folder.

    This function iterates through the uploaded files, filters for `.txt` files,
    saves them in the designated `testcase_directory`, and returns the list of saved paths.

    Args:
        files (list): List of file objects uploaded via a web form (e.g., Flask `request.files.getlist()`)

    Returns:
        list: List of full file paths of successfully saved `.txt` files.
    """
    copied_files = []
    for file in files:
        # Ensure we are saving the file correctly
        if file.filename.endswith('.txt'):
            # Ensure only the filename is used, not any folder path
            filename = os.path.basename(file.filename)

            # Join with the testcases directory
            file_path = os.path.join(testcase_directory, filename)
            print(f"Saving file to:{file_path}")

            # Create directories if they don't exist
            directory_path = os.path.dirname(file_path)
            if not os.path.exists(directory_path):
                os.makedirs(directory_path)  # Create missing directories

            # Save the file to the directory
            file.save(file_path)

            copied_files.append(file_path)

    return copied_files


def format_result(results):
    """
    Processes a list of result dictionaries, formatting the 'result' field
    for entries starting with "✅ Final Itinerary:" and marking others as no itinerary.

    Args:
        results (list of dict): Each dict contains at least a 'result' key.

    Returns:
        list of dict: Updated list with new keys 'formatted_result' and optionally 'itinerary_status'.
    """
    for result in results:
        result_str = result['result']              
        if result_str.startswith("✅ Final Itinerary:"):
            # Slice out the part after "✅ Final Itinerary:" and remove leading 'y:' if present
            inner_dict = result_str[len("✅ Final Itinerary:"):].strip()           
            # Remove leading 'y:' if present
            if inner_dict.startswith("y:"):
                inner_dict = inner_dict[2:].strip()

            # Strip curly braces and extra spaces
            inner_dict = inner_dict.strip("{}").strip()

            # Remove all single quotes
            inner_dict = inner_dict.replace("'", "")

            # Format the result string properly
            formatted_result = f"✅ Final Itinerary: {inner_dict}"

            # Update the 'formatted_result' key in the dictionary with the formatted result
            result['formatted_result'] = formatted_result 
        else:
            # If the result doesn't match, leave it as is
            result['formatted_result'] = "⚠ NO ITINERARY"
            result['itinerary_status'] = 'no_itinerary'
            result['formatted_result'] = result_str            
    return results 


@app.route('/', methods=['GET', 'POST'])
def input_form():
    """
    Handle both manual and file-based input submissions.

    This route processes form data for customer preferences, validation, 
    and saving the input as text files. It also handles file uploads, 
    validates them, processes the data, and finds the best itinerary based 
    on the provided test cases.

    Methods:
        - GET: Renders the input form for user interaction.
        - POST: 
            - 'manual': Validates and processes manual inputs from the user, 
              saves them to a file, and computes the best itinerary.
            - 'file': Handles file uploads, processes the test case files, 
              and computes the best itinerary.

    Flow:
        - Receives form input for customer preferences or file uploads.
        - Validates the inputs and saves them as text files.
        - If valid files are uploaded, processes them and generates an itinerary.
        - Displays success or error messages accordingly.
    """
    if request.method == 'POST':
        input_type = request.form.get('input_type')  # Get the selected input type (manual or file)

        # If input type is 'manual'
        if input_type == 'manual':
            # Manual Input
            hops = request.form.get('hops')
            customers = request.form.get('customers')
            customers_dataset = request.form.get('preferences')
        
            errors = []

            # Validate hops
            if not hops or not hops.isdigit() or int(hops) <= 0:
                errors.append("Hops must be a positive integer (2 - 25).")

            # Validate customers
            if not customers or not customers.isdigit() or int(customers) <= 0:
                errors.append("Customers must be a positive integer.(max 250).")

            # Validate customer preferences
            if not customers_dataset:
                errors.append("Customer preferences cannot be empty.")
            else:
                customer_data, pref_errors = validate_preferences(customers_dataset)
                errors.extend(pref_errors)

            if errors:
                for e in errors:
                    flash(e, "danger")
                # re-render form with previous values
                return render_template('input_form.html', hops=hops, customers=customers, preferences=customers_dataset)

            # If validation passed, save the data to a file
            flash("✅ Successfully received input data!")

            # Prepare the text data to be written to the file
            data_to_store = f"{hops}\n{customers}\n{customers_dataset}\n"

            # Define the file path - formatting timestamp (name the file using hops and customers for unique naming)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  
            file_name = f"testcase_{timestamp}.txt"  
            file_path = os.path.join(testcase_directory, file_name)

            # Write the data to the .txt file
            with open(file_path, 'w') as file:
                file.write(data_to_store)
            # Optionally, you can show the saved input
            flash(f"✅ Testcase saved as {file_name}!", "success")
            valid_file_details,json_file_path = load_inputs_from_folder(testcase_directory)   
            
            # Perform core logic operation - start 
            try:               
              with open(json_file_path,"r") as json_file:
                 json_data = json.load(json_file)                                                                                 
                 results = find_best_itinerary(json_data)   
                 #print("Raw Result:",results)                
                 formatted_results = format_result(results)
                 #print("formatted_results",formatted_results)
                 # After successfully processing JSON data, pass results to the template
                 return render_template('input_form.html', results=formatted_results)
                 
            except Exception as e: 
                flash(f"❌ Error while processing JSON file: {str(e)}", "danger")


            # Perform core logic operation - end

            # Return to the input form and show the saved data
            return render_template('input_form.html', hops=hops, customers=customers, saved_data=data_to_store)

        # If input type is 'file'
        elif input_type == 'file':
            # File Input (Upload from Folder)
            files = request.files.getlist('folder_input')  # Get the uploaded files
            
            if not files:
                flash("❌ No files were selected.", "danger")
                return render_template('input_form.html')

            # Process the files and copy them to the project folder
            copied_files = process_and_copy_files(files)

            if copied_files:
                
                flash(f"✅ Successfully received {len(copied_files)} input file(s) data.", "info")
                # After uploading, load and validate the files
                valid_file_details,json_file_path = load_inputs_from_folder(testcase_directory) 
                
                # Perform core logic operation - start 
                try:               
                  with open(json_file_path,"r") as json_file:
                     json_data = json.load(json_file)                                                                                 
                     results = find_best_itinerary(json_data)                                      
                     formatted_results = format_result(results)     
                     print(f"Results being passed to template: {formatted_results}")
                     # After successfully processing JSON data, pass results to the template
                     return render_template('input_form.html', results=formatted_results)
                 
                except Exception as e: 
                    flash(f"❌ Error while processing JSON file: {str(e)}", "danger")
                # Perform core logic operation - start 
            else:
                flash("❌ No valid .txt files were selected.", "danger")

            return render_template('input_form.html')

    # GET request
    return render_template('input_form.html')



@app.route('/clear', methods=['POST'])
def clear_data():
    """
    Clears all files in the 'testcases' folder when a POST request with 
    the action 'clear' is received.

    This route listens for a POST request triggered by the 'clear' action. 
    Upon receiving this request, it checks for the existence of the 'testcases' 
    directory and removes all files and subdirectories within it. If successful, 
    it flashes a success message; otherwise, it flashes an error message.

    Methods:
        - POST: 
            - If the action is 'clear', this route will delete all files and 
              subdirectories inside the 'testcases' folder and redirect to the 
              input form page with a success or failure message.

    Flow:
        - Receives a POST request from the form with the 'clear' action.
        - Deletes all files and subdirectories in the 'testcases' directory.
        - Displays a success or failure message.
        - Redirects to the input form page after the operation.
    """
    if request.method == 'POST':
        if request.form.get("action") == "clear":
            current_working_dir = os.getcwd()
            # Build the path to the 'testcases' folder
            input_files_dir = os.path.join(current_working_dir, "testcases")
            try:
                # Check if the 'testcases' folder exists
                if os.path.exists(input_files_dir):
                    # Delete all files inside the 'testcases' folder
                    for filename in os.listdir(input_files_dir):
                        file_path = os.path.join(input_files_dir, filename)
                        try:
                            if os.path.isfile(file_path):
                                os.remove(file_path)  # Delete file
                            elif os.path.isdir(file_path):
                                shutil.rmtree(file_path)  # Delete subdirectories
                        except Exception as e:
                            print(f"Error deleting file {file_path}: {e}")

                    flash("Testcase files have been cleared successfully.", "success")
                else:
                    flash("Testcase folder not found.", "danger")

            except Exception as e:
                flash(f"Error while clearing data: {str(e)}", "danger")

            # Redirect to refresh the page after clearing
            return redirect(url_for('input_form'))

    return render_template("input_form.html")

            


if __name__ == "__main__":
    def open_browser():
        """
        Opens the default web browser and navigates to the Flask app's URL. 
        This function is called after a short delay to ensure the flask server is running. 
        """
        webbrowser.open("http://127.0.0.1:5000/")
    
    threading.Thread(target=lambda: app.run(debug=True, use_reloader=False)).start()
    threading.Timer(1.0,open_browser).start()
    


