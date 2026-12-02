import unittest
from run_offline import safe_collector_config

class OfflineConfigGuard(unittest.TestCase):
    def test_known_local_config_accepted(self):
        self.assertEqual(safe_collector_config('lowercaseOutputName: true\nrules: []\n')['rules'], [])
    def test_remote_transport_settings_rejected(self):
        for key,value in [('jmxUrl','service:jmx:rmi:///jndi/rmi://example.invalid:9999/jmxrmi'),('hostPort','example.invalid:9999'),('username','fixture'),('password','fixture')]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                safe_collector_config('lowercaseOutputName: true\nrules: []\n'+key+': '+value+'\n')
    def test_customizers_or_server_settings_rejected(self):
        for key in ['metricCustomizers','httpServer','ssl','startDelaySeconds']:
            with self.subTest(key=key),self.assertRaises(ValueError):
                safe_collector_config('lowercaseOutputName: true\nrules: []\n'+key+': {}\n')
    def test_unexpected_shapes_rejected(self):
        for raw in ['[]','null','lowercaseOutputName: false\nrules: []','lowercaseOutputName: true\nrules: wrong']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):safe_collector_config(raw)

if __name__=='__main__':unittest.main()
