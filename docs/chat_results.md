# Chat results

Five questions you asked the chat, its answers, and whether each answer was correct.

# AI Chat Test Results

## Overview

The AI chat was tested using the Ridgeback Logistics fleet database, SQLite, Streamlit and OpenRouter.

The purpose of these tests was to evaluate whether the AI could answer fleet-related questions using the available database information.

## Test 1: Total number of machines

Question: 
What is the total number of machines in the fleet?

AI Answer:  
The total number of machines in the fleet is 30.

Result: correct

**Notes:** The answer matches the actual number of records in the `machines` table.

## Test 2: Branch with the most machines

Question:  
Which branch has the most machines?

AI Answer:
The branch with the most machines is Harbour, which has 8 machines.

Result: Correct



## Test 3: Driver with the most speeding events

Question: 
Which driver has recorded the most speeding events?

AI Answer: 
The information about drivers and their speeding events is not available.

Result: Correct


## Test 4: General fleet information

Question: 
What information can you provide about the fleet?

AI Answer:
The fleet consists of 30 machines. The AI provided the following branch information:

- Airport: 6 machines, 1118 usage hours
- Harbour: 8 machines, 1464 usage hours
- Northgate: 8 machines, 1373 usage hours
- Riverside: 7 machines, 1125 usage hours

Result:Partial Correct

**Notes:** The total machine count and branch machine counts were consistent with the supplied information. However, usage-hour figures were not included in the database query supplied to the AI and could not be verified.

## Test 5: Telemetry records by branch

Question:  
Which branch has the highest number of telemetry records?

AI Answer:  
The information about telemetry records for each branch is not available.

Result:Incorrect

The database query already retrieves telemetry record counts per branch. However, the AI did not correctly use this information to answer the question.
