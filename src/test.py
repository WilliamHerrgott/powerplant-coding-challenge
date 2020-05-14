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
        payload = open('payloads/payload1.json', 'r')
        response = self.app.post('/productionplan',
                                 data=payload,
                                 content_type='application/json',
                                 follow_redirects=True)

        payload.close()
        self.assertEqual(response.status_code, 201)
    
    # Test if the load from the payload is unachievable
    def testPayloadLoadTooHigh(self):
        payload = open('payloads/payloadLoadTooHigh.json', 'r')
        response = self.app.post('/productionplan',
                                data=payload,
                                content_type='application/json',
                                follow_redirects=True)

        payload.close()
        self.assertEqual(response.status_code, 400)

    # Test if the payload doesn't exist
    def testLoadNotExisting(self):
        payload = open('payloads/testLoadNotExisting.json', 'r')
        response = self.app.post('/productionplan',
                                data=payload,
                                content_type='application/json',
                                follow_redirects=True)

        payload.close()
        self.assertEqual(response.status_code, 400)
    
    # Test if the payload isn't present in the body
    def testFuelsNotExisting(self):
        payload = open('payloads/testFuelsNotExisting.json', 'r')
        response = self.app.post('/productionplan',
                                data=payload,
                                content_type='application/json',
                                follow_redirects=True)

        payload.close()
        self.assertEqual(response.status_code, 400)

    


if __name__ == '__main__':
    unittest.main()