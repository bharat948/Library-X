import csv
import json
import os
import requests
from datetime import datetime

def extract_test_cases(csv_file_path, json_output_path=None):
    """
    Reads a CSV file and extracts all values from the 'Test Case' column,
    then stores them into a JSON file.
    """
    test_cases = []
    
    # Try different encodings
    encodings = ['utf-8-sig', 'utf-8', 'cp1252', 'latin-1', 'iso-8859-1']
    csvfile = None
    reader = None
    successful_encoding = None
    
    for encoding in encodings:
        try:
            csvfile = open(csv_file_path, mode='r', encoding=encoding, errors='strict')
            # Read the entire file to verify encoding works
            content = csvfile.read()
            csvfile.close()
            
            # Now open it again for CSV reading
            csvfile = open(csv_file_path, mode='r', encoding=encoding)
            reader = csv.DictReader(csvfile)
            successful_encoding = encoding
            print(f"✅ Successfully opened file with encoding: {encoding}")
            break
        except (UnicodeDecodeError, StopIteration) as e:
            if csvfile:
                csvfile.close()
            continue
    
    if not reader:
        raise ValueError(f"Could not read CSV file with any supported encoding: {encodings}")
    
    with csvfile:
        # Ensure 'Test Case' column exists
        if 'Test Case' not in reader.fieldnames:
            raise ValueError(f"CSV does not contain a 'Test Case' column. Available columns: {reader.fieldnames}")
        
        # Extract test case values
        for row in reader:
            test_case = row.get('Test Case')
            if test_case:
                test_cases.append(test_case)

    # Prepare JSON data
    output_data = {"TestCases": test_cases}

    # Determine output path
    if not json_output_path:
        base, _ = os.path.splitext(csv_file_path)
        json_output_path = base + ".json"

    # Write JSON to file
    with open(json_output_path, mode='w', encoding='utf-8') as jsonfile:
        json.dump(output_data, jsonfile, indent=4, ensure_ascii=False)

    print(f"✅ Extracted {len(test_cases)} test cases")
    print(f"✅ JSON file successfully saved at: {json_output_path}")
    return test_cases


def save_results(results, output_file_path):
    """
    Save results to JSON file.
    """
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4, ensure_ascii=False)


def execute_test_cases(json_file_path, api_url="http://127.0.0.1:8000/315", output_file_path="final_sanity.json"):
    """
    Reads test cases from JSON file and executes them against the API.
    All questions are asked in the same contextId.
    Updates the output file after each query execution.
    
    Args:
        json_file_path: Path to the JSON file containing test cases
        api_url: API endpoint URL
        output_file_path: Path to save the results (default: final_sanity.json)
    """
    # Read test cases from JSON
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    test_cases = data.get('TestCases', [])
    
    if not test_cases:
        print("❌ No test cases found in JSON file")
        return
    
    print(f"📋 Found {len(test_cases)} test cases to execute")
    
    # Generate unique IDs for this test run
    thread_id = datetime.now().strftime("%Y%m%d%H%M%S")
    context_id = "1"  
    
    # Prepare results container
    results = {
        "test_run_info": {
            "timestamp": datetime.now().isoformat(),
            "thread_id": thread_id,
            "context_id": context_id,
            "api_url": api_url,
            "total_test_cases": len(test_cases),
            "status": "in_progress"
        },
        "results": []
    }
    
    # Create output file at the start
    print(f"📝 Creating output file: {output_file_path}")
    save_results(results, output_file_path)
    
    # Execute each test case
    for index, query in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"🔄 Executing test case {index}/{len(test_cases)}")
        print(f"Query: {query[:100]}..." if len(query) > 100 else f"Query: {query}")
        
        # Prepare payload
        payload = {
            "user_id": "testlogs",
            "searchQuery": query,
            "followUpQuestions": False,
            "cubeId": "",
            "threadId": thread_id,
            "contextId": context_id,
            "errorDetails": None,
            "projectName": "default",
            "outliers": [
                {
                    "month_year": "May 2023",
                    "open_cases": 328
                }
            ],
            "UserDetails": {
                "user_id": "Test_for_flow",
                "user_name": "sample_question",
                "email": "",
                "role": ["Usher", "Designer_Admin"],
                "department": ""
            }
        }
        
        # Make API request
        try:
            response = requests.post(
                api_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=60  # 60 second timeout
            )
            
            # Parse response
            result = {
                "test_case_number": index,
                "query": query,
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "response": None,
                "error": None,
                "timestamp": datetime.now().isoformat()
            }
            
            if response.status_code == 200:
                try:
                    result["response"] = response.json()
                    print(f"✅ Success - Status: {response.status_code}")
                except json.JSONDecodeError:
                    result["response"] = response.text
                    result["error"] = "Response is not valid JSON"
                    print(f"⚠️  Warning - Response is not valid JSON")
            else:
                result["error"] = response.text
                print(f"❌ Failed - Status: {response.status_code}")
                
        except requests.exceptions.Timeout:
            result = {
                "test_case_number": index,
                "query": query,
                "status_code": None,
                "success": False,
                "response": None,
                "error": "Request timeout (>60s)",
                "timestamp": datetime.now().isoformat()
            }
            print(f"❌ Failed - Timeout")
            
        except requests.exceptions.RequestException as e:
            result = {
                "test_case_number": index,
                "query": query,
                "status_code": None,
                "success": False,
                "response": None,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
            print(f"❌ Failed - Error: {str(e)}")
        
        # Add result to results list
        results["results"].append(result)
        
        # Update summary statistics
        successful = sum(1 for r in results["results"] if r["success"])
        failed = len(results["results"]) - successful
        results["test_run_info"]["completed"] = len(results["results"])
        results["test_run_info"]["successful"] = successful
        results["test_run_info"]["failed"] = failed
        results["test_run_info"]["success_rate"] = f"{(successful/len(results['results'])*100):.2f}%"
        
        # Save to file immediately after each query
        save_results(results, output_file_path)
        print(f"💾 Progress saved to {output_file_path} ({index}/{len(test_cases)} completed)")
    
    # Mark as completed
    results["test_run_info"]["status"] = "completed"
    save_results(results, output_file_path)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"📊 TEST EXECUTION SUMMARY")
    print(f"{'='*60}")
    print(f"Total Test Cases: {len(test_cases)}")
    print(f"✅ Successful: {results['test_run_info']['successful']}")
    print(f"❌ Failed: {results['test_run_info']['failed']}")
    print(f"Success Rate: {results['test_run_info']['success_rate']}")
    print(f"\n💾 Final results saved to: {output_file_path}")
    
    return results


# Example usage
if __name__ == "__main__":
    # Step 1: Extract test cases from CSV
    csv_path = r"C:\Users\bharat.patidar\Downloads\Inovaare scenarios Test cases (1) (2) 2(Test Scenarios).csv"
    json_path = extract_test_cases(csv_path)
    
    # Step 2: Execute test cases
    print("\n" + "="*60)
    print("Starting API test execution...")
    print("="*60)
    
    # Get the JSON path (if extract_test_cases returns path, use it; otherwise construct it)
    if isinstance(json_path, list):
        base, _ = os.path.splitext(csv_path)
        json_path = base + ".json"
    
    results = execute_test_cases(
        json_file_path=json_path,
        api_url="http://127.0.0.1:8000/315",
        output_file_path="final_sanity.json"
    )