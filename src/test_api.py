"""
Test script for FastAPI endpoints
Run this after starting the server to test all endpoints
"""
import requests
import json
from typing import Dict

BASE_URL = "http://localhost:8000"

# Sample code for testing
SAMPLE_CODE = """
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)

def find_max(numbers):
    max_num = numbers[0]
    for num in numbers:
        if num > max_num:
            max_num = num
    return max_num
"""

BUGGY_CODE = """
def divide_numbers(a, b):
    return a / b

def get_first_item(items):
    return items[0]
"""


def print_response(endpoint: str, response: requests.Response):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"Endpoint: {endpoint}")
    print(f"Status Code: {response.status_code}")
    print(f"{'='*60}")
    
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2))
    else:
        print(f"Error: {response.text}")
    
    print(f"{'='*60}\n")


def test_health_check():
    """Test health check endpoint"""
    print("\nTesting Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print_response("GET /health", response)
    return response.status_code == 200


def test_code_review():
    """Test code review endpoint"""
    print("\nTesting Code Review...")
    
    payload = {
        "code": SAMPLE_CODE,
        "review_type": "comprehensive",
        "language": "python",
        "context": "Utility functions for list operations"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/review",
        json=payload
    )
    print_response("POST /api/v1/review", response)
    return response.status_code == 200


def test_security_review():
    """Test security-focused review"""
    print("\nTesting Security Review...")
    
    payload = {
        "code": SAMPLE_CODE,
        "review_type": "security",
        "language": "python"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/review",
        json=payload
    )
    print_response("POST /api/v1/review (security)", response)
    return response.status_code == 200


def test_performance_review():
    """Test performance-focused review"""
    print("\nTesting Performance Review...")
    
    payload = {
        "code": SAMPLE_CODE,
        "review_type": "performance",
        "language": "python"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/review",
        json=payload
    )
    print_response("POST /api/v1/review (performance)", response)
    return response.status_code == 200


def test_test_generation():
    """Test unit test generation"""
    print("\nTesting Test Generation...")
    
    payload = {
        "code": SAMPLE_CODE,
        "language": "python",
        "test_framework": "pytest"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/generate-tests",
        json=payload
    )
    print_response("POST /api/v1/generate-tests", response)
    return response.status_code == 200


def test_code_explanation():
    """Test code explanation"""
    print("\nTesting Code Explanation...")
    
    payload = {
        "code": SAMPLE_CODE,
        "language": "python",
        "detail_level": "medium"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/explain",
        json=payload
    )
    print_response("POST /api/v1/explain", response)
    return response.status_code == 200


def test_refactoring():
    """Test refactoring suggestions"""
    print("\n🔧 Testing Refactoring Suggestions...")
    
    payload = {
        "code": SAMPLE_CODE,
        "language": "python",
        "focus_areas": ["readability", "performance"]
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/refactor",
        json=payload
    )
    print_response("POST /api/v1/refactor", response)
    return response.status_code == 200


def test_bug_detection():
    """Test bug detection"""
    print("\nTesting Bug Detection...")
    
    payload = {
        "code": BUGGY_CODE,
        "language": "python",
        "error_message": "ZeroDivisionError: division by zero"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/detect-bugs",
        json=payload
    )
    print_response("POST /api/v1/detect-bugs", response)
    return response.status_code == 200


def test_code_analysis():
    """Test static code analysis"""
    print("\nTesting Code Analysis (No AI)...")
    
    payload = {
        "code": SAMPLE_CODE,
        "language": "python"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/analyze",
        json=payload
    )
    print_response("POST /api/v1/analyze", response)
    return response.status_code == 200


def test_complexity_analysis():
    """Test complexity analysis"""
    print("\nTesting Complexity Analysis...")
    
    payload = {
        "code": SAMPLE_CODE,
        "language": "python"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/complexity",
        json=payload
    )
    print_response("POST /api/v1/complexity", response)
    return response.status_code == 200


def test_invalid_syntax():
    """Test with invalid syntax"""
    print("\nTesting Invalid Syntax Handling...")
    
    invalid_code = "def broken_function(\n    print('missing closing parenthesis'"
    
    payload = {
        "code": invalid_code,
        "review_type": "comprehensive",
        "language": "python"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/review",
        json=payload
    )
    print_response("POST /api/v1/review (invalid syntax)", response)
    return response.status_code == 400  # Should return 400 for bad request


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("STARTING API TESTS")
    print("="*60)
    print("\nMake sure the server is running: python main.py")
    print("Or: uvicorn main:app --reload")
    
    try:
        results = {
            "Health Check": test_health_check(),
            "Code Review": test_code_review(),
            "Security Review": test_security_review(),
            "Performance Review": test_performance_review(),
            "Test Generation": test_test_generation(),
            "Code Explanation": test_code_explanation(),
            "Refactoring": test_refactoring(),
            "Bug Detection": test_bug_detection(),
            "Code Analysis": test_code_analysis(),
            "Complexity Analysis": test_complexity_analysis(),
            "Invalid Syntax": test_invalid_syntax(),
        }
        
        print("\n" + "="*60)
        print("TEST RESULTS")
        print("="*60)
        
        for test_name, passed in results.items():
            status = "PASSED" if passed else "FAILED"
            print(f"{test_name:.<40} {status}")
        
        total = len(results)
        passed = sum(results.values())
        print(f"\n{passed}/{total} tests passed")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to server!")
        print("Make sure the server is running on http://localhost:8000")
        print("Start it with: python main.py")


if __name__ == "__main__":
    main()