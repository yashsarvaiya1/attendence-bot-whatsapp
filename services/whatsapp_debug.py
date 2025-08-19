# services/whatsapp_debug.py
import requests
from dotenv import load_dotenv
import os
import logging
import json

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppDebugService:
    def __init__(self):
        self.token = os.getenv("WHATSAPP_TOKEN")
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        self.api_version = os.getenv("WHATSAPP_API_VERSION", "v18.0")
        self.to_number = os.getenv("WHATSAPP_TO")
        
        self.base_url = f"https://graph.facebook.com/{self.api_version}/{self.phone_number_id}/messages"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        # Log all configuration
        logger.info("🔧 CURRENT CONFIGURATION:")
        logger.info(f"API Version: {self.api_version}")
        logger.info(f"Phone Number ID: {self.phone_number_id}")
        logger.info(f"Target Number: {self.to_number}")
        logger.info(f"Token Length: {len(self.token) if self.token else 'None'}")
        logger.info(f"Base URL: {self.base_url}")

    def test_token_validity(self):
        """Test if the access token is valid"""
        logger.info("🧪 Testing Access Token...")
        try:
            # Test token with /me endpoint
            test_url = f"https://graph.facebook.com/{self.api_version}/me"
            response = requests.get(test_url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Token Valid - App: {data.get('name', 'Unknown')}")
                return True, data
            else:
                logger.error(f"❌ Token Invalid: {response.status_code} - {response.text}")
                return False, response.text
        except Exception as e:
            logger.error(f"❌ Token test error: {e}")
            return False, str(e)

    def test_phone_number(self):
        """Test if phone number ID is valid"""
        logger.info("📱 Testing Phone Number ID...")
        try:
            # Get phone number info
            phone_url = f"https://graph.facebook.com/{self.api_version}/{self.phone_number_id}"
            response = requests.get(phone_url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Phone Number Valid: {json.dumps(data, indent=2)}")
                return True, data
            else:
                logger.error(f"❌ Phone Number Invalid: {response.status_code} - {response.text}")
                return False, response.text
        except Exception as e:
            logger.error(f"❌ Phone number test error: {e}")
            return False, str(e)

    def test_webhook_subscription(self):
        """Test webhook subscription"""
        logger.info("🔗 Testing Webhook Subscription...")
        try:
            # Get webhook subscriptions
            webhook_url = f"https://graph.facebook.com/{self.api_version}/{self.phone_number_id}/subscribed_apps"
            response = requests.get(webhook_url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Webhook Subscriptions: {json.dumps(data, indent=2)}")
                return True, data
            else:
                logger.error(f"❌ Webhook test failed: {response.status_code} - {response.text}")
                return False, response.text
        except Exception as e:
            logger.error(f"❌ Webhook test error: {e}")
            return False, str(e)

    def send_test_message(self):
        """Send a simple test message"""
        logger.info("💬 Sending Test Message...")
        try:
            payload = {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": self.to_number,
                "type": "text",
                "text": {
                    "body": f"🧪 DEBUG TEST MESSAGE\nTime: {os.popen('date').read().strip()}\nPhone ID: {self.phone_number_id[-4:]}"
                }
            }
            
            logger.info(f"Payload: {json.dumps(payload, indent=2)}")
            
            response = requests.post(self.base_url, json=payload, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Message Sent: {json.dumps(data, indent=2)}")
                return True, data
            else:
                logger.error(f"❌ Message Failed: {response.status_code} - {response.text}")
                
                # Detailed error analysis
                try:
                    error_data = response.json()
                    error = error_data.get('error', {})
                    
                    logger.error(f"Error Code: {error.get('code')}")
                    logger.error(f"Error Type: {error.get('type')}")
                    logger.error(f"Error Message: {error.get('message')}")
                    logger.error(f"Error Subcode: {error.get('error_subcode')}")
                    
                    # Common solutions
                    if error.get('code') == 100:
                        logger.error("🔧 SOLUTION: Phone Number ID is wrong or permissions missing")
                        logger.error("   → Check Meta Business Manager for correct Phone Number ID")
                        logger.error("   → Ensure System User has whatsapp_business_messaging permission")
                    
                    elif error.get('code') == 190:
                        logger.error("🔧 SOLUTION: Access token expired or invalid")
                        logger.error("   → Generate new token from System User")
                        
                except Exception as parse_error:
                    logger.error(f"Could not parse error: {parse_error}")
                
                return False, response.text
                
        except Exception as e:
            logger.error(f"❌ Send message error: {e}")
            return False, str(e)

    def comprehensive_test(self):
        """Run all tests"""
        logger.info("🚀 STARTING COMPREHENSIVE WHATSAPP DEBUG TEST")
        logger.info("=" * 60)
        
        results = {}
        
        # Test 1: Token
        token_ok, token_result = self.test_token_validity()
        results['token'] = {'status': token_ok, 'data': token_result}
        
        # Test 2: Phone Number
        phone_ok, phone_result = self.test_phone_number()
        results['phone'] = {'status': phone_ok, 'data': phone_result}
        
        # Test 3: Webhook
        webhook_ok, webhook_result = self.test_webhook_subscription()
        results['webhook'] = {'status': webhook_ok, 'data': webhook_result}
        
        # Test 4: Send Message
        message_ok, message_result = self.send_test_message()
        results['message'] = {'status': message_ok, 'data': message_result}
        
        # Summary
        logger.info("=" * 60)
        logger.info("📊 TEST RESULTS SUMMARY:")
        logger.info(f"✅ Token Valid: {token_ok}")
        logger.info(f"✅ Phone Number Valid: {phone_ok}")
        logger.info(f"✅ Webhook Subscribed: {webhook_ok}")
        logger.info(f"✅ Message Sending: {message_ok}")
        
        overall_success = token_ok and phone_ok and message_ok
        logger.info(f"🎯 OVERALL STATUS: {'✅ WORKING' if overall_success else '❌ NEEDS FIX'}")
        logger.info("=" * 60)
        
        return results

# Quick test function
def quick_debug():
    """Quick debug function to run from anywhere"""
    debug_service = WhatsAppDebugService()
    return debug_service.comprehensive_test()
