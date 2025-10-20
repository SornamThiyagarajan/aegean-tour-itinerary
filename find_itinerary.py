import json
import os 
import time 


def generate_possible_itinerary_set(H):
    """
    Generate all possible itineraries for a given number of hops (H), with each hop having two possible transport types: 'by-sea' or 'airborne'.

    Args:
        H (int): The number of hops in the journey. Each hop can either be 'by-sea' or 'airborne'.

    Returns:
        list: A list of lists, where each inner list represents a possible itinerary. Each itinerary is a list of strings, either 'by-sea' or 'airborne', for each hop.

    Raises:
        ValueError: If the input value for `H` is less than 0 (non-negative integer is expected).

    Example:
        >>> generate_possible_itinerary_set(3)
        [['by-sea', 'by-sea', 'by-sea'],
         ['airborne', 'by-sea', 'by-sea'],
         ['by-sea', 'airborne', 'by-sea'],
         ['by-sea', 'by-sea', 'airborne']]

    Description:
        This function computes all valid itineraries for a journey with `H` hops, considering two modes of transport: 'by-sea' and 'airborne'. 
        It generates:
        - One itinerary where all hops are 'by-sea'.
        - Multiple itineraries where one hop is 'airborne', with each hop being replaced one by one with 'airborne'.
        
        Example for `H = 3`:
        - The first itinerary: ['by-sea', 'by-sea', 'by-sea'] (all hops by sea).
        - The second: ['airborne', 'by-sea', 'by-sea'] (first hop is airborne).
        - The third: ['by-sea', 'airborne', 'by-sea'] (second hop is airborne).
        - The fourth: ['by-sea', 'by-sea', 'airborne'] (third hop is airborne).
    """
    if H < 0:
        raise ValueError("Number of hops (H) must be a non-negative integer.")

    possible_itineraries = []

    # Add the scenario where all hops are 'by-sea'
    possible_itineraries.append(['by-sea'] * H)

    # Add itineraries where one hop is 'airborne' at different positions
    for airborne_hop in range(H):
        itinerary = ['by-sea'] * H
        itinerary[airborne_hop] = 'airborne'
        possible_itineraries.append(itinerary)

    return possible_itineraries

def check_customer_satisification(itinerary, customers_datasets):
    """
    Check if a given itinerary satisfies all customer preferences from multiple datasets.

    Args:
        itinerary (list): A list representing the journey, with transport modes for each hop (e.g., ['by-sea', 'airborne', 'by-sea']).
        customers_datasets (list of lists): A list of customer datasets, where each dataset is a list of tuples. 
                                            Each tuple contains a hop index and the preferred transport mode ('by-sea' or 'airborne') for that hop.

    Returns:
        bool: True if the itinerary satisfies all customers' preferences; False if any customer is not satisfied.

    Raises:
        ValueError: If `itinerary` is not a list or if `customers_datasets` is not a list of lists.

    Example:
        >>> itinerary = ['by-sea', 'airborne', 'by-sea']
        >>> customers_datasets = [
        >>>     [(0, 'by-sea'), (1, 'airborne')],
        >>>     [(2, 'by-sea')]
        >>> ]
        >>> check_customer_satisification(itinerary, customers_datasets)
        True

    Description:
        This function checks whether a given itinerary satisfies the preferences of all customers in the `customers_datasets` list. 
        Each customer dataset consists of a list of tuples, where each tuple specifies a hop index and the transport preference for that hop. 
        If any customer's preference does not match the itinerary at the corresponding hop, the function returns `False`. 
        If all customers' preferences are satisfied, it returns `True`.

        For example:
        - If `itinerary = ['by-sea', 'airborne', 'by-sea']` and 
          `customers_datasets = [[(0, 'by-sea'), (1, 'airborne')], [(2, 'by-sea')]]`, 
          the function will return `True` because:
          - The first customer prefers hop 0 as 'by-sea' and hop 1 as 'airborne', both of which match the itinerary.
          - The second customer prefers hop 2 as 'by-sea', which also matches the itinerary.

    """
    if not isinstance(itinerary, list):
        raise ValueError("The itinerary must be a list.")
    if not all(isinstance(dataset, list) for dataset in customers_datasets):
        raise ValueError("The customers' datasets must be a list of lists.")

    # Iterate over each customer's preferences
    for each_customer_dataset in customers_datasets:
        customer_satisified = False
        # Check if the itinerary satisfies the customer's preferences for each hop
        for each_hop, each_transport in each_customer_dataset:
            if itinerary[each_hop] == each_transport:
                customer_satisified = True
                break
        
        # If any customer is not satisfied, return False
        if not customer_satisified:
            return False

    # If all customers are satisfied, return True
    return True

def find_right_itinerary(testcase):
    """
    Find the right itinerary that satisfies the customer preferences from a given set of possible itineraries.

    Args:
        testcase (dict): A dictionary containing the following keys:
            - 'hops' (int): The number of hops in the itinerary.
            - 'data' (list of lists): The customer datasets, where each dataset is a list of tuples.
              Each tuple contains a hop index and the transport preference ('by-sea' or 'airborne') for that hop.

    Returns:
        str: A string message indicating the result:
            - "✅ Final Itinerary: {...}" if a valid itinerary is found that satisfies all customers.
            - "❌ NO ITINERARY" if no valid itinerary satisfies all customer preferences.

    Raises:
        KeyError: If the 'hops' or 'data' keys are missing in the input `testcase` dictionary.
        TypeError: If the 'hops' is not an integer or 'data' is not a list of lists.

    Example:
        >>> testcase = {'hops': 3, 'data': [[(0, 'by-sea'), (1, 'airborne')], [(2, 'by-sea')]]}
        >>> find_right_itinerary(testcase)
        "✅ Final Itinerary: {0: 'by-sea', 1: 'airborne', 2: 'by-sea'}"

    Description:
        This function generates all possible itineraries based on the number of hops (`hops`). For each possible itinerary,
        it checks whether it satisfies all customer preferences using the `check_customer_satisification` function. If a valid
        itinerary is found, it returns a formatted message with the itinerary. If no itinerary satisfies all customers, it returns
        a message indicating no valid itinerary was found.
    """
    possible_itinerary_list = generate_possible_itinerary_set(testcase['hops'])
    
    # Iterate through each possible itinerary and check customer satisfaction
    for each_set in possible_itinerary_list:
        if check_customer_satisification(each_set, testcase['data']):
            result = {i: each_set[i] for i in range(testcase['hops'])}
            return "✅ Final Itinerary:" + str(result)
    
    # If no valid itinerary is found
    return "❌  NO ITINERARY"




def find_best_itinerary(json_data):
    """
    Find the best itinerary for a list of test cases by processing each one and measuring the time taken to find a valid itinerary.

    Args:
        json_data (list): A list of dictionaries, where each dictionary represents a test case. Each test case should
                          contain the following keys:
            - 'filename' (str): The name of the file associated with the test case.
            - 'hops' (int): The number of hops in the itinerary.
            - 'data' (list of lists): A list of customer preferences, where each customer preference is a list of tuples,
              with each tuple containing a hop index and the preferred transport ('by-sea' or 'airborne').

    Returns:
        list: A list of dictionaries, each containing:
            - 'filename' (str): The name of the file.
            - 'result' (str): The final itinerary result, either a valid itinerary or "❌ NO ITINERARY".
            - 'time_duration_ms' (float): The time taken to process the test case, in milliseconds.

    Raises:
        KeyError: If a test case is missing any of the required keys (i.e., 'filename', 'hops', or 'data').
        TypeError: If the 'hops' value is not an integer or 'data' is not a list of lists.

    Example:
        >>> json_data = [
        >>>     {
        >>>         'filename': 'testcase_1.txt',
        >>>         'hops': 3,
        >>>         'data': [[(0, 'by-sea'), (1, 'airborne')], [(2, 'by-sea')]]
        >>>     },
        >>>     {
        >>>         'filename': 'testcase_2.txt',
        >>>         'hops': 2,
        >>>         'data': [[(0, 'airborne')], [(1, 'by-sea')]]
        >>>     }
        >>> ]
        >>> results = find_best_itinerary(json_data)
        >>> print(results)
        [
        >>>     {'filename': 'testcase_1.txt', 'result': '✅ Final Itinerary: {0: "by-sea", 1: "airborne", 2: "by-sea"}', 'time_duration_ms': 12.34},
        >>>     {'filename': 'testcase_2.txt', 'result': '❌ NO ITINERARY', 'time_duration_ms': 10.56}
        >>> ]
    
    Description:
        This function processes a list of test cases, finding the best itinerary for each case by calling the `find_right_itinerary` function.
        It also measures the time taken to process each test case. The result for each test case is appended to the `results` list,
        which is then returned. Each test case’s result contains the filename, the final itinerary result, and the time taken to compute it.
    """
    print("✅ JSON file generated. Now loading...")
    results = []
    
    # Iterate over each test case in the input data
    for each_tcs in json_data:
        print("\n")
        print(f"Processing testcase: {each_tcs['filename']}")   
        
        # Start timing the execution for the test case
        start_time = time.perf_counter()

        # Call the find_right_itinerary function to get the result for the test case
        result = find_right_itinerary(each_tcs)
        
        # End timing the execution
        end_time = time.perf_counter()

        # Calculate the time duration in milliseconds
        time_duration = (end_time - start_time) * 1000
        
        # Ensure time_duration_ms is always a float, even if calculation failed
        time_duration_ms = round(time_duration, 2) if isinstance(time_duration, (int, float)) else 0.0

        # Append the result for the current test case to the results list
        results.append({
            'filename': each_tcs['filename'],
            'result': result,
            'time_duration_ms': time_duration_ms
        })
        print(f"Completed testcase: {each_tcs['filename']}") 
    return results
