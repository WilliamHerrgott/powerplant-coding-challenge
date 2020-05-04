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
        # creates a test client
        self.app = app.test_client()
        # propagate the exceptions to the test client
        self.app.testing = True 

    def tearDown(self):
        pass 

    def testPayloadExists(self):
        data = {'payload_path': 'payloads/payload1.json'}

        response = self.app.post('/api/payload',
                                data=json.dumps(data),
                                content_type='application/json',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 201)
    
    def testPayloadDoesntExist(self):
        data = {'payload_path': 'notPayload/payload1.json'}

        response = self.app.post('/api/payload',
                                data=json.dumps(data),
                                content_type='application/json',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 400)

    def testPayloadLoadTooHigh(self):
        data = {'payload_path': 'payloads/payloadLoadTooHigh.json'}

        response = self.app.post('/api/payload',
                                data=json.dumps(data),
                                content_type='application/json',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 400)

    def testNoPayload(self):

        response = self.app.post('/api/payload',
                                follow_redirects=True)

        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()