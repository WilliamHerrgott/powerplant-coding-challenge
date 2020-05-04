from api import app

import unittest
import json

class MyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pass 

    @classmethod
    def tearDownClass(cls):
        pass 

    def setUp(self):
        # Creates a test client
        self.app = app.test_client()

        # Propagate the exceptions to the test client
        self.app.testing = True 

    def tearDown(self):
        pass 

    # Test if the payload exists
    def testPayloadExists(self):
        data = {'payload_path': 'payloads/payload1.json'}

        response = self.app.post('/api/payload',
                                data=json.dumps(data),
                                content_type='application/json',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 201)
    
    # Test if the payload doesn't exist
    def testPayloadDoesntExist(self):
        data = {'payload_path': 'notPayload/payload1.json'}

        response = self.app.post('/api/payload',
                                data=json.dumps(data),
                                content_type='application/json',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 400)

    # Test if the load from the payload is unachievable
    def testPayloadLoadTooHigh(self):
        data = {'payload_path': 'payloads/payloadLoadTooHigh.json'}

        response = self.app.post('/api/payload',
                                data=json.dumps(data),
                                content_type='application/json',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 400)

    # Test if the payload isn't present in the body
    def testNoPayload(self):
        response = self.app.post('/api/payload',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()