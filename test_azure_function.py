"""Test script to verify Azure Function deployment."""
import requests
import json

def test_azure_function(function_url: str, hours: int = 24):
    """Test the deployed Azure Function."""
    try:
        url = f"{function_url}/api/manual-trigger?hours={hours}"
        print(f"Testing: {url}")
        
        response = requests.get(url, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Function executed successfully!")
            print(f"Total updates: {result.get('total_updates', 0)}")
            return True
        else:
            print(f"❌ Function failed: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ Error testing function: {e}")
        return False

if __name__ == "__main__":
    # Replace with your actual function app URL
    FUNCTION_URL = "https://your-function-app-name.azurewebsites.net"
    test_azure_function(FUNCTION_URL)