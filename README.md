# Aegean Tour Itinerary Solver

## TABLE OF CONTENTS
      - [Project Description](#project-description)
      - [Problem Statement](#problem-statement)
      - [Problem Understanding  & Specification](#problem-understanding-specification)
      - [Valid Itinerary Conditions](#valid-itinerary-conditions)
      - [Invalid or Infeasibile Cases](#invalid-or-infeasibile-cases)
      - [Solution Strategy](#solution-strategy)
      - [Flow Chart or Visual Breakdown](#flow-chart)
      - [Sample Input & Output](#sample-input-output)
      - [Project Structure](#project-structure)
      - [Tools & Tech Stack Overview](#tools-tech-stack-overview)
      - [Installation & Usage Instructions](#installation-usage-instructions)
      - [Input & Output Scenario Combinations](#input-output-testcases)
      - [Output Screenshots](#output-screenshots)

# Project Description
### The Aegean Tour Itinerary Solver is a python flask based UI tool designed to generate an optimized travel itinerary for a sequence of island hops in Aegean Sea.  
### The program considers customer preferences for the mode of transport between islands(either airborne or by-sea) and aims to minimize costly airborne hops while 
### ensuring that each customer has at least one of their preferred transport modes included in the itinerary. This solution is ideal for tour operators aiming to 
### balance cost, emission and customer sastisification by automatically selecting the best combination of transportation modes between island hops.

# Problem Statment: 
## Given a fixed number of island hops H and customer preferences on the mode of transportation for specific hops, produce an itinerary where:
    - each of the H hops is either by-sea or airborne. 
    - each customer's preferences are satisfied by including atleast one of their preferred hops witht the preferred means of transportation.
    - the total number of airborne hops in the itinerary is minimized.
    - if no such itinerary exists, the program outputs "NO ITINERARY". 
    - there can be atmost 250 customers.


# Problem Understanding  & Specification: 
    ### The goal of the problem is to find a valid itinerary of island hops that satisfies customer preferences while minimizing the number of airborne hops.

    1. 1st Input: Integer H -> the number of island hops (H+1 islands) (assume hop 2 to 25)
                  -  the minimum possible hop count starts with 2 and maximum is considered as 25 (assumption => 25 hops)
    2. 2nd Input: Integer C -> the number of customers 
                  - maximum 0 to 250 customers 
    3. 3rd Input: Based on the number of customer one line per customer, each line has a list of pairs h t ,
                  - where h (island hop) and t is the means of transport (either by airborne or by-sea)

    4. Important to Note: 
                          - Each pair will occur atmost once for a single customer -> (pairs are unique, no duplicate or redundancy for a single customer)
                          - Each customer wants to specify atleast one hop (>=1 hop , transport pairs are allowed)
                          - Each customer wants airborne transport on atmost one hop to keep airborne preferences limited. ( <= 1 airborne is allowed in the itinerary)
                          - A customer is satisfied if atleast one of their preferred hop+transport pairs appears in the final itinerary
                          - if no such possible itinerary exists, return output as "NO ITINERARY"
                          
   

# Valid Iitnerary Conditions:
     1. Each hop (from 0 to hop-1) must have exactly one transport mode. 
     2. The itinerary must include atleast one matching hop from each customer's list 
     3. Only one airborne hop per customer request is allowed in preferences - this is a key to simplify the search space. 

# Invalid or Infeasibile Cases:
### An itinerary is impossible (NO ITINERARY) when:
     1. There is no way to satisfy all customers simultaneously (eg, conflicting requirements between customer preference for same hop)
     2. Customer request mutually exclusive preferences that cant co-exist in any single itinerary.
     3. All possible combinations of airborne hops have been tried, but none satisfy all customers 


# Solution Strategy: 
    1. Generate all the possible combination of itineraries (H+1) with minimal airborne usage which starts from 0 and then one and so on.. 
    2. For each generated itinerary: 
          - check if it satisfies all the customers , then set a satisfiication flag to TRUE.
          - return the first itinerary with the least airborne hops (0 or 1) that satisfies all the customer. 
          - if not, set a satisfication flag to FALSE and return NO ITINERARY.

# Flow Chart or Visual Breakdown:
###                                                          +--------------------------+
###                                                          |     Start: Read Inputs   |
###                                                          +------------+-------------+
###                                                                       |
###                                                                       |
###                                                                       v
###                                                          +---------------------------------+
###                                                          |  Generate all itineraries       |
###                                                          | with 0 to H airborne hops (H+1) |
###                                                          +------------+--------------------+
###                                                                       |
###                                                                       v
###                                                          +----------------------------+
###                                                          |  For each itinerary:       |
###                                                          |  - Check if all customers  |
###                                                          |    are satisfied           |
###                                                          +------------+---------------+
###                                                                       |
###                                                             +---------+---------+
###                                                             |                   |
###                                                             v                   v
###                                                          [Satisfied]       [Not Satisfied]
###                                                             |                   |
###                                                             v                   v
###                                                          +----------------+     |
###                                                          |Return Itinerary|     |
###                                                          +----------------+     |
###                                                                                 v
###                                                                         Try next itinerary
###                                                                                 |
###                                                                                 v
###                                                                      +--------------------+
###                                                                      | If none work,return|
###                                                                      |   "NO ITINERARY"   |
###                                                                      +--------------------+


# Sample Input & Output Observation: 
### Input Given: 
###                 6 
###                 4
###                 0 by-sea, 2 by-sea, 3 by-sea
###                 0 by-sea, 5 airborne
###                 0 airborne, 5 by-sea
###                 2 airborne 

###  Explanation: 
     1. no of hops = 6 which means there are 7 island and 6 hop counts with either of airborne or by-sea as means of transport 
     2. no of customers = 4 
     3. Customer preferences:
             - Customer 1 is happy with hop 0, 2 or 3 as by-sea 
             - Customer 2 is happy with hop 0 as by-sea or 5 as airborne 
             - Customer 3 is happy with hop 0 as airborne or 5 as by-sea
             - Customer 4 is happy with hop 2 as airborne
     4. As per the flowchat with the number of hop counts, find all the possible itinerary options for the above input: 
               Hop Count is 6 , so the possible itinerary are as below (Below are the maximum possible scenario for all itinerary which is H+1)
            
            +-------------------------------------------------------------------------------------+
            |  0           1          2         3          4           5             Possible_Set |
            +-------------------------------------------------------------------------------------+
            | by-sea     by-sea     by-sea    by-sea     by-sea       by-sea           1          |
            +-------------------------------------------------------------------------------------+
            | airborne   by-sea     by-sea    by-sea     by-sea       by-sea           2          |
            +-------------------------------------------------------------------------------------+
            | by-sea     airborne   by-sea    by-sea     by-sea       by-sea           3          |
            +-------------------------------------------------------------------------------------+
            |  by-sea     by-sea     airborne  by-sea     by-sea       by-sea          4          |
            +-------------------------------------------------------------------------------------+
            | by-sea     by-sea     by-sea    airborne   by-sea       by-sea           5          | 
            +-------------------------------------------------------------------------------------+
            |  by-sea     by-sea     by-sea    by-sea     airborne     by-sea          6          |
            +-------------------------------------------------------------------------------------+
            |  by-sea     by-sea     by-sea    by-sea     by-sea       airborne        7          |
            +-------------------------------------------------------------------------------------+

     
     5. Now with this possible itinerary generated, check every itinerary with customer preferences
     6. If the itinerary and the customer preferences are matching with the means of transport 
              - check the minimum airborne usage itinerary for optimal and return the itinerary as final result 
     7. for the above input, the 4th set is the only itinerary which satisfies all 4 customers and atmost 1 airborne condition

           +-------------------------------------------------------------------------------------+
           |  0           1          2         3          4           5             Possible_Set |
           |-------------------------------------------------------------------------------------|          
           |  by-sea     by-sea     airborne  by-sea     by-sea       by-sea           4         |
           +-------------------------------------------------------------------------------------+

     Hence the final output: 
           0 by-sea, 1 by-sea, 2 airborne, 3 by-sea, 4 by-sea, 5 by-sea 
           
          - Minimum airborne hop : 1 
          - All customers are satisfied 


# Project Structure 
##       aegean_tour_itinerary
##       |
##       |__README.md            -> Documentation 
##       |__input_testcases      -> Set of input testcases covers all the possible scenarios 
##       |__main.py              -> main app to execute
##       |__templates
##            |__input_form.html  -> flask web page to receive and get inputs 
##       |__find_itinerary.py     -> core logic to execute and find result 
##       |__testcases             -> automatically generate folder while running 
##       |__valid_testcases.json  -> automatically generate while running when valid testcases are identified 
##       |__requirement.txt       -> includes Flask >= 2.3.0 < 3.0 (optional pip install Flask)
##       |__sample_input          -> folder contains list of input scenarios 
##           |__ <<list-of-text-files>>.txt  
##       |__sample_output         -> sample_output folder contains screenshot for both manual and file upload inputs 
##           |__screenshot 
##               


# Tools & Tech Stack Overview:
##   Programming Language :  Python 3 
##   Web Framework        :  Flask, Jinja2  
##   Frontend Tech        :  HTML5, CSS, JavaScript 
##   Python Modules       : Standard Libraries 
##                                - os , json, shutil, glob, time, datetime, threading, webbrowser
##                        : Flask Modules: 
##                                - Flask, render_template, request, flash,redirect, url_for
##   Tools                : Visual Studio 


# Add Installation & Usage Instructions 
## Step1:  Clone the Repository 
             - git clone 
             - cd aegean_tour_itinerary 
## Step2:  Set up a Virtual Environment (Recommend)
              - python -m venv venv 
                source venv/bin/activate 
## Step3:  Install Dependencies 
               - pip install -r requirement.txt (requirment should be Flask>=2.3.0, <3.0)
## Step4:  Run the application 
               - python main.py 

## This willl launch the Flask web app and a browser window automatically open with the input form 
## 
## Step5:   Enter the input either by manual or by loading the folder path of testcases 
             - for manual enter the number of hop , number of customer and customer preference data in the input validation form 
             - for load data, select the folder which contains the testcase(.txt) files and click submit
             - After submit, the input gets validated and generate the JSON file for valid inputs 
             - once JSON files are created , the backend process the data with possible itinerary and display the output in the below format 
                  - Filename 
                  - Result:  Final Itinerary list or NO ITINERARY 
                  - Time Duration for processing in milliseconds 



# Input Testcases & Expected Output: 
### |---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
### | Filename         | Hops | Customers | Data (Journey)                                                                                                           | Expected Output                                                                        |
### | ---------------- | ---- | --------- | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------|
### | 001_testcase.txt | 1    | 1         | [[0,"by-sea"]]                                                                                                           | ✅ Final Itinerary: 0: by-sea                                                          |
### | 002_testcase.txt | 3    | 3         | [[0,"by-sea"], [1,"by-sea"], [2,"by-sea"]]                                                                               | ✅ Final Itinerary: 0: by-sea, 1: by-sea, 2: by-sea                                    |
### | 003_testcase.txt | 3    | 2         | [[0,"by-sea"],[1,"airborne"]], [[2,"by-sea"]]                                                                            | ✅ Final Itinerary: 0: by-sea, 1: by-sea, 2: by-sea                                    |
### | 004_testcase.txt | 2    | 2         | [[0,"airborne"]], [[0,"by-sea"]]                                                                                         | ❌ NO ITINERARY                                                                        |
### | 005_testcase.txt | 1    | 2         | [[0,"airborne"]], [[0,"by-sea"]]                                                                                         | ❌ NO ITINERARY                                                                        |
### | 006_testcase.txt | 4    | 3         | [[0,"airborne"]], [[1,"airborne"]], [[2,"airborne"]]                                                                     | ❌ NO ITINERARY                                                                        |
### | 007_testcase.txt | 3    | 3         | [[0,"by-sea"]], [[0,"airborne"]], [[1,"by-sea"]]                                                                         | ❌ NO ITINERARY                                                                        |
### | 008_testcase.txt | 4    | 4         | [[0,"by-sea"],[1,"airborne"]], [[0,"by-sea"]], [[2,"by-sea"]], [[3,"airborne"]]                                          | ✅ Final Itinerary: 0: by-sea, 1: by-sea, 2: by-sea, 3: airborne                       |
### | 009_testcase.txt | 2    | 3         | [[0,"airborne"]], [[1,"by-sea"]], [[0,"by-sea"]]                                                                         | ❌ NO ITINERARY                                                                        |
### | 010_testcase.txt | 3    | 3         | [[0,"airborne"]], [[1,"airborne"]], [[2,"airborne"]]                                                                     | ❌ NO ITINERARY                                                                        |
### | 011_testcase.txt | 2    | 250       | [[1,"by-sea"],[0,"airborne"]], [[1,"by-sea"],[0,"by-sea"]], [[1,"by-sea"],[0,"by-sea"]], ...                             | ❌ NO ITINERARY                                                                        |
### | 012_testcase.txt | 4    | 3         | [[0,"airborne"],[1,"by-sea"]], [[2,"airborne"]], [[3,"by-sea"]]                                                          | ✅ Final Itinerary: 0: by-sea, 1: by-sea, 2: airborne, 3: by-sea                       |
### | 013_testcase.txt | 2    | 2         | [[0,"by-sea"]], [[1,"by-sea"]]                                                                                           | ✅ Final Itinerary: 0: by-sea, 1: by-sea                                               |
### | 014_testcase.txt | 6    | 4         | [[0,"by-sea"],[2,"by-sea"],[3,"by-sea"]], [[0,"by-sea"],[5,"airborne"]], [[0,"airborne"],[5,"by-sea"]], [[2,"airborne"]] | ✅ Final Itinerary: 0: by-sea, 1: by-sea, 2: airborne, 3: by-sea, 4: by-sea, 5: by-sea |
### | 015_testcase.txt | 2    | 1         | [[0,"by-sea"],[1,"airborne"]]                                                                                            | ✅ Final Itinerary: 0: by-sea, 1: by-sea                                               |
### |---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+


# Output & ScreenShots: 
### The output and screenshot for both manual and file upload tests can be found in the project folder under sample_output/screenshots. 

           









