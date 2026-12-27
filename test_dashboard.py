import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from dashboard import Handler


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_page(self):
        with urlopen(self.base) as response:
            self.assertIn(b'Monitoring dashboard', response.read())

    def test_run(self):
        with urlopen(self.base + '/api/run?samples=20&seed=42') as response:
            data = json.load(response)
        self.assertEqual(len(data['logs']), 20)
        self.assertEqual(data['report']['metrics']['samples'], 20)

    def test_invalid_samples(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + '/api/run?samples=0')
        self.assertEqual(error.exception.code, 400)
