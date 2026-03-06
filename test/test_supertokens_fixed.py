#!/usr/bin/env python3
"""
SuperTokens API Testing Script - Fixed Version
Tests all SuperTokens endpoints with proper authentication headers
"""

import requests
import json
import sys
from typing import Dict, Optional

class SuperTokensAPITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.access_token = None
        self.refresh_token = None
        self.front_token = None
        
    def _get_auth_headers(self) -> Dict[str, str]:
        """Get authentication headers for protected requests"""
        headers = {}
        if self.access_token:
            headers['Authorization'] = f'Bearer {self.access_token}'
            headers['st-access-token'] = self.access_token
        if self.front_token:
            headers['front-token'] = self.front_token
        return headers
        
    def test_server_health(self) -> bool:
        """Test if the server is running and SuperTokens is enabled"""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                print("✅ Server is running")
                print(f"   Authentication: {data.get('authentication', 'Unknown')}")
                return data.get('authentication') == 'SuperTokens'
            else:
                print("❌ Server not responding correctly")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Cannot connect to server: {e}")
            return False
    
    def signup_user(self, email: str, password: str) -> Dict:
        """Test user signup"""
        print(f"\n🔐 Testing signup for: {email}")
        
        payload = {
            "formFields": [
                {"id": "email", "value": email},
                {"id": "password", "value": password}
            ]
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/auth/signup",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Signup successful!")
                print(f"   User ID: {result.get('user', {}).get('id', 'Unknown')}")
                self._extract_tokens(response)
                return result
            else:
                result = response.json() if response.content else {"error": "No response content"}
                print(f"   ❌ Signup failed: {result}")
                return result
            
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Request failed: {e}")
            return {"error": str(e)}
    
    def signin_user(self, email: str, password: str) -> Dict:
        """Test user signin"""
        print(f"\n🔑 Testing signin for: {email}")
        
        payload = {
            "formFields": [
                {"id": "email", "value": email},
                {"id": "password", "value": password}
            ]
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/auth/signin",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Signin successful!")
                print(f"   User ID: {result.get('user', {}).get('id', 'Unknown')}")
                self._extract_tokens(response)
                return result
            else:
                result = response.json() if response.content else {"error": "No response content"}
                print(f"   ❌ Signin failed: {result}")
                return result
            
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Request failed: {e}")
            return {"error": str(e)}
    
    def _extract_tokens(self, response: requests.Response):
        """Extract SuperTokens authentication tokens from response"""
        if 'st-access-token' in response.headers:
            self.access_token = response.headers['st-access-token']
            print(f"   🔑 Access token stored")
        
        if 'st-refresh-token' in response.headers:
            self.refresh_token = response.headers['st-refresh-token'] 
            print(f"   🔄 Refresh token stored")
            
        if 'front-token' in response.headers:
            self.front_token = response.headers['front-token']
            print(f"   🎯 Front token stored")
    
    def get_user_profile(self) -> Dict:
        """Test getting user profile (requires authentication)"""
        print(f"\n👤 Testing user profile retrieval")
        
        if not self.access_token:
            print("   ❌ No access token available - please signin first")
            return {"error": "No authentication token"}
        
        try:
            headers = self._get_auth_headers()
            response = self.session.get(
                f"{self.base_url}/api/v1/user/profile",
                headers=headers
            )
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Profile retrieved successfully!")
                return result
            else:
                print(f"   ❌ Profile retrieval failed")
                return {"error": response.text}
            
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Request failed: {e}")
            return {"error": str(e)}


def main():
    """Run the SuperTokens API tests"""
    tester = SuperTokensAPITester()
    
    print("="*60)
    print("SuperTokens API Testing")
    print("="*60)
    
    # Test server health
    if not tester.test_server_health():
        print("\n⚠️  Server health check failed. Ensure the server is running.")
        sys.exit(1)
    
    # Test signup
    test_email = "test@example.com"
    test_password = "TestPassword123!"
    
    tester.signup_user(test_email, test_password)
    
    # Test signin
    tester.signin_user(test_email, test_password)
    
    # Test profile
    tester.get_user_profile()
    
    print("\n" + "="*60)
    print("Testing Complete")
    print("="*60)


if __name__ == "__main__":
    main()
