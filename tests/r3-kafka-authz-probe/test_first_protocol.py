"""Loopback-only TLS/SCRAM protocol fixtures. No sandbox credentials or endpoints."""
import base64
import hashlib
import hmac
import importlib.util
import io
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import ssl
import struct
import subprocess
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]
PACKAGE = REPO / 'packaging/r3-kafka-authz-probe'
JDK = Path(os.environ.get('AUTH_TEST_JDK', '/tmp/kaas-tls-jdk21-root/usr/lib/jvm/java-21-openjdk-21.0.12.0.8-1.2.el9.x86_64'))
SDK = Path(os.environ.get('AUTH_TEST_SDK_DIR', '/tmp/kaas-auth-compile/libs'))
HOST = 'kaas-dev-kafka-bootstrap.kaas-kafka.svc'
S = lambda value: struct.pack('>h', len(value.encode())) + value.encode()
B = lambda value: struct.pack('>i', len(value)) + value
I = lambda value: struct.pack('>i', value)
H = lambda value: struct.pack('>h', value)

def take(sock, length):
    data = b''
    while len(data) < length:
        chunk = sock.recv(length - len(data))
        if not chunk:
            raise EOFError()
        data += chunk
    return data

class AuthorizationBroker:
    def __init__(self, ctx, mode, password, canary, kind, phase):
        self.ctx, self.mode, self.password, self.canary = ctx, mode, password, canary
        self.kind,self.phase=kind,phase
        self.principal="kaas-r3-config-observer" if kind=="ADMIN" and phase!="negative" else "kaas-sbx-a-producer"
        self.headers, self.errors = [], []
        self.sock = socket.socket()
        self.sock.bind(('127.0.0.1', 0))
        self.sock.listen(1)
        self.sock.settimeout(7)
        self.port = self.sock.getsockname()[1]
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()

    def request(self, connection, expected):
        size = struct.unpack('>i', take(connection, 4))[0]
        assert 0 < size <= 1048576
        data = take(connection, size)
        api, version, corr, length = struct.unpack('>hhih', data[:10])
        assert (api, version) == expected
        assert data[10:10 + length] == b'kaas-r3-read-only-authz'
        assert corr == len(self.headers) + 1
        self.headers.append((api, version, corr))
        return corr, data[10 + length:]

    def send(self, connection, corr, body):
        payload = I(corr) + body
        connection.sendall(I(len(payload)) + payload)

    def auth(self, connection, corr, error=0, token=b'', suffix=b''):
        # A synthetic secret-like error string must never be exposed by client.
        message = S(self.canary) if error else H(-1)
        self.send(connection, corr, H(error) + message + B(token) + struct.pack('>q', 0) + suffix)

    def serve(self):
        try:
            raw, _ = self.sock.accept()
            raw.settimeout(7)
            with raw, self.ctx.wrap_socket(raw, server_side=True) as conn:
                corr, body = self.request(conn, (17, 1))
                assert body == S('SCRAM-SHA-512')
                if self.mode == 'oversize':
                    conn.sendall(I(1048577))
                    return
                if self.mode == 'truncated':
                    conn.sendall(I(100) + b'xx')
                    return
                if self.mode == 'timeout':
                    time.sleep(5.3)
                    return
                self.send(conn, corr, H(0) + I(1) + S('SCRAM-SHA-512'))
                corr, body = self.request(conn, (36, 1))
                token = body[4:]
                assert struct.unpack('>i', body[:4])[0] == len(token)
                assert token.startswith(b'n,,n='+self.principal.encode()+b',r=')
                client_bare = token[3:]
                nonce = token.rsplit(b'r=', 1)[1]
                if self.mode == 'early58':
                    self.auth(conn, corr, error=58)
                    return
                salt = b'offline-synthetic-salt'
                server_nonce = nonce + b'loopback-server'
                if self.mode == 'bad_nonce':
                    server_nonce = b'wrong-nonce'
                iterations = 1000000000 if self.mode == 'iterations' else 4096
                first = b'r=' + server_nonce + b',s=' + base64.b64encode(salt) + b',i=' + str(iterations).encode()
                self.auth(conn, corr, token=first)
                if self.mode == 'iterations':
                    return
                try:
                    corr, body = self.request(conn, (36, 1))
                except EOFError:
                    if self.mode == 'bad_nonce':
                        return
                    raise
                final = body[4:]
                final_bare, proof64 = final.rsplit(b',p=', 1)
                auth = client_bare + b',' + first + b',' + final_bare
                salted = hashlib.pbkdf2_hmac('sha512', self.password, salt, 4096)
                client_key = hmac.digest(salted, b'Client Key', 'sha512')
                stored = hashlib.sha512(client_key).digest()
                signature = hmac.digest(stored, auth, 'sha512')
                proof = bytes(a ^ b for a, b in zip(client_key, signature))
                valid_proof = hmac.compare_digest(base64.b64decode(proof64), proof)
                if self.mode in ('reject', 'corr', 'other', 'trailing', 'wrong_password'):
                    if self.mode == 'wrong_password':
                        assert not valid_proof
                    self.auth(conn, corr + (1 if self.mode == 'corr' else 0), error=29 if self.mode == 'other' else 58,
                              suffix=b'junk' if self.mode == 'trailing' else b'')
                    return
                assert valid_proof
                server_key = hmac.digest(salted, b'Server Key', 'sha512')
                server_sig = hmac.digest(server_key, auth, 'sha512')
                if self.mode == 'bad_signature':
                    server_sig = bytes(64)
                token = b'' if self.mode == 'empty_final' else b'v=' + base64.b64encode(server_sig)
                self.auth(conn, corr, token=token)
                if self.mode in ('bad_signature', 'empty_final'):
                    return
                target='kaas-sbx-b-events' if self.kind=='META' and self.phase=='negative' else 'kaas-sbx-a-events'
                if self.kind=='META' or self.phase=='negative':
                    corr, body = self.request(conn, (3, 4))
                    assert body == I(1)+S(target)+b'\x00'
                    error=(29 if self.mode in ['denied','wrong_resource_denied'] else (31 if self.mode=='wrong_layer' else 0)) if self.kind=='META' else 0
                    name='unrelated-topic' if self.mode=='wrong_resource_denied' and self.kind=='META' else target
                    partition=H(0)+I(0)+I(0)+I(1)+I(0)+I(1)+I(0)
                    topic_data=H(error)+S(name)+b'\x00'+(I(0) if error else I(1)+partition)
                    metadata=I(0)+I(1)+I(0)+S('127.0.0.1')+I(self.port)+H(-1)+S('fixture-cluster')+I(0)+I(1)+topic_data
                    self.send(conn,corr+(1 if self.mode=='metadata_corr' else 0),metadata)
                    if self.kind=='META':return
                corr,body=self.request(conn,(32,1))
                assert body==I(1)+b'\x02'+S('kaas-sbx-a-events')+I(1)+S('retention.ms')+b'\x00'
                error=29 if self.mode in ['denied','wrong_resource_denied','wrong_type_denied'] else (31 if self.mode=='wrong_layer' else 0)
                name='unrelated-topic' if self.mode=='wrong_resource_denied' else 'kaas-sbx-a-events'
                resource_type=3 if self.mode=='wrong_type_denied' else 2
                config=S('retention.ms')+S('21600000')+b'\x00'+b'\x01'+b'\x00'+I(0)
                result=H(error)+(S(self.canary) if error else H(-1))+bytes([resource_type])+S(name)+(I(0) if error else I(1)+config)
                self.send(conn,corr+(1 if self.mode=='config_corr' else 0),I(0)+I(1)+result)
        except (ssl.SSLError, ConnectionResetError, BrokenPipeError, EOFError):
            pass  # Client is required to terminate malformed/untrusted streams.
        except Exception as error:
            self.errors.append(type(error).__name__)  # Never record tokens/credentials.
        finally:
            self.sock.close()


OBSERVED=[]
class FirstAuthorizationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory(prefix='kaas-authz-first-');cls.work=Path(cls.temp.name);cls.password=secrets.token_urlsafe(24).encode();cls.canary='synthetic-private-authz-canary'
  assert hashlib.sha256((SDK/'kafka-clients-4.2.1.redhat-00003.jar').read_bytes()).hexdigest()=='5f13fa84c366c1b20388aadfea9b0539654563bc90bcacd2515c849e8d37e669'
  subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN='+HOST,'-addext','subjectAltName=DNS:'+HOST,'-keyout',str(cls.work/'server.key'),'-out',str(cls.work/'server.crt')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15)
  cls.context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);cls.context.load_cert_chain(cls.work/'server.crt',cls.work/'server.key')
  subprocess.run([str(JDK/'bin/javac'),'-proc:none','--release','17','-Xlint:all','-classpath',str(SDK/'*'),'-d',str(cls.work),str(PACKAGE/'source/KafkaAuthorizationProbe.java'),str(Path(__file__).with_name('LoopbackAuthorization.java'))],check=True,capture_output=True,timeout=30)
 @classmethod
 def tearDownClass(cls):cls.temp.cleanup()
 def case(self,kind,phase,mode,want,rpcs):
  broker=AuthorizationBroker(self.context,mode,self.password,self.canary,kind,phase);role='observer' if kind=='ADMIN' and phase!='negative' else 'tenant'
  result=subprocess.run([str(JDK/'bin/java'),'-cp',str(self.work)+os.pathsep+str(SDK/'*'),'LoopbackAuthorization',str(broker.port),str(self.work/'server.crt'),kind,phase,role],input=self.password,capture_output=True,timeout=20)
  broker.thread.join(timeout=8);actual=result.stdout.decode().strip()
  OBSERVED.append({'case':kind,'phase':phase,'fixture_mode':mode,'actual':actual,'expected':want+':'+str(rpcs),'RPC_headers':broker.headers,'fixture_errors':broker.errors,'process_exit':result.returncode})
  self.assertFalse(broker.thread.is_alive());self.assertEqual(broker.errors,[]);self.assertEqual(result.returncode,0);self.assertEqual(actual,want+':'+str(rpcs));self.assertEqual(len(broker.headers),rpcs)
  for secret in [self.password,self.canary.encode(),hashlib.sha256(self.password).hexdigest().encode(),base64.b64encode(self.password)]:self.assertNotIn(secret,result.stdout+result.stderr)
 def test_01_META_before(self):self.case('META','positive_before','valid','OWN_METADATA_OK',4)
 def test_02_META_foreign_denied(self):self.case('META','negative','denied','FOREIGN_DESCRIBE_DENIED',4)
 def test_03_META_after(self):self.case('META','positive_after','valid','OWN_METADATA_OK',4)
 def test_04_META_wrong_resource_cannot_pass(self):self.case('META','negative','wrong_resource_denied','METADATA_MISMATCH',4)
 def test_05_META_wrong_correlation_cannot_pass(self):self.case('META','negative','metadata_corr','UNCLASSIFIED_FAILURE',4)
 def test_06_META_wrong_error_layer_cannot_pass(self):self.case('META','negative','wrong_layer','METADATA_MISMATCH',4)
 def test_07_META_unexpected_foreign_success_visible(self):self.case('META','negative','valid','FOREIGN_DESCRIBE_ALLOWED',4)
 def test_08_ADMIN_owner_before(self):self.case('ADMIN','positive_before','valid','DESCRIBE_CONFIGS_OK',4)
 def test_09_ADMIN_tenant_denied_with_own_control(self):self.case('ADMIN','negative','denied','DESCRIBE_CONFIGS_DENIED',5)
 def test_10_ADMIN_owner_after(self):self.case('ADMIN','positive_after','valid','DESCRIBE_CONFIGS_OK',4)
 def test_11_ADMIN_wrong_resource_cannot_pass(self):self.case('ADMIN','negative','wrong_resource_denied','CONFIG_RESPONSE_MISMATCH',5)
 def test_12_ADMIN_wrong_resource_type_cannot_pass(self):self.case('ADMIN','negative','wrong_type_denied','CONFIG_RESPONSE_MISMATCH',5)
 def test_13_ADMIN_wrong_correlation_cannot_pass(self):self.case('ADMIN','negative','config_corr','UNCLASSIFIED_FAILURE',5)
 def test_14_ADMIN_wrong_error_layer_cannot_pass(self):self.case('ADMIN','negative','wrong_layer','CONFIG_RESPONSE_MISMATCH',5)
 def test_15_ADMIN_unexpected_success_visible(self):self.case('ADMIN','negative','valid','DESCRIBE_CONFIGS_OK',5)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FirstAuthorizationTests))
 Path(os.environ['R3_AUTHZ_FIRST_RESULT']).write_text(json.dumps({'status':'PASS' if result.wasSuccessful()else 'FAIL','tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'observations':OBSERVED,'source_sha256':hashlib.sha256((PACKAGE/'source/KafkaAuthorizationProbe.java').read_bytes()).hexdigest(),'loopback_only':True,'existing_AUTH_tests_rerun':False,'Kafka_topic_value_bytes':0},indent=2)+'\n')
 raise SystemExit(0 if result.wasSuccessful()else 1)
