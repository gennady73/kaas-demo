"""Offline synthetic localhost TLS fixtures only. Requires local cryptography and a cached JDK21.0.12; never downloads or contacts a cluster."""
from pathlib import Path
import datetime,subprocess,json,hashlib,tempfile,shutil,os
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
G=Path(__file__).resolve().parents[2];B=G/'packaging/r3-kafka-tls-probe';T=G/'tests/kafka-tls-probe';O=B/'evidence/backend-pin-fix';O.mkdir(parents=True,exist_ok=True);J=Path(os.environ.get('KAAS_TLS_JAVA_HOME','/tmp/kaas-tls-jdk21-root/usr/lib/jvm/java-21-openjdk-21.0.12.0.8-1.2.el9.x86_64'))/'bin'
with tempfile.TemporaryDirectory(prefix='kaas-tls-loopback-') as tmp:
 d=Path(tmp);classes=d/'classes';classes.mkdir();now=datetime.datetime.now(datetime.timezone.utc)
 key=rsa.generate_private_key(public_exponent=65537,key_size=2048);name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Offline fixture root')])
 ca=(x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(days=2)).not_valid_after(now+datetime.timedelta(days=30)).add_extension(x509.BasicConstraints(ca=True,path_length=0),True).sign(key,hashes.SHA256()))
 (d/'ca.crt').write_bytes(ca.public_bytes(serialization.Encoding.PEM));shutil.copyfile(B/'fixtures/wrong-ca.crt',d/'wrong-ca.crt');(d/'malformed.crt').write_text('not a certificate')
 for fixture,sans in [('good',['kaas-dev-kafka-bootstrap.kaas-kafka.svc']),('good-other',['kaas-dev-kafka-bootstrap.kaas-kafka.svc']),('expired',['kaas-dev-kafka-bootstrap.kaas-kafka.svc']),('no-san',[]),('wildcard',['kaas-dev-kafka-bootstrap.kaas-kafka.svc','*.test.invalid']),('contains-bad',['kaas-dev-kafka-bootstrap.kaas-kafka.svc','kaas-r3-hostname-mismatch.invalid'])]:
  k=rsa.generate_private_key(public_exponent=65537,key_size=2048)
  before=now-datetime.timedelta(days=5 if fixture=='expired' else 1);after=now-datetime.timedelta(days=2) if fixture=='expired' else now+datetime.timedelta(days=10)
  c=x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Offline fixture leaf')])).issuer_name(name).public_key(k.public_key()).serial_number(x509.random_serial_number()).not_valid_before(before).not_valid_after(after).add_extension(x509.BasicConstraints(ca=False,path_length=None),True)
  if sans:c=c.add_extension(x509.SubjectAlternativeName([x509.DNSName(s) for s in sans]),False)
  cert=c.sign(key,hashes.SHA256());(d/(fixture+'.p12')).write_bytes(pkcs12.serialize_key_and_certificates(b'fixture',k,cert,[ca],serialization.BestAvailableEncryption(b'offline-fixture-only')))
 cmd=[str(J/'javac'),'-proc:none','--release','17','-Xlint:all','-d',str(classes),str(B/'source/TlsBoundaryProbe.java'),str(T/'LoopbackTlsTests.java')]
 c=subprocess.run(cmd,capture_output=True,timeout=45);(O/'javac.stdout').write_bytes(c.stdout);(O/'javac.stderr').write_bytes(c.stderr)
 if c.returncode:raise SystemExit('Compile failed: '+c.stderr.decode()[:1000])
 run=[str(J/'java'),'-Xmx256m','-cp',str(classes),'LoopbackTlsTests',str(d)]
 r=subprocess.run(run,capture_output=True,timeout=90);(O/'java-tests.stdout').write_bytes(r.stdout);(O/'java-tests.stderr').write_bytes(r.stderr)
 print(r.stdout.decode());print(r.stderr.decode()[:1500]);print('Java test exit',r.returncode)
 (O/'java-result.json').write_text(json.dumps({'exit_code':r.returncode,'runtime':'Red Hat Java21.0.12 from cached digest-verified base','command':run,'compile_command':cmd,'test_source_sha256':hashlib.sha256((T/'LoopbackTlsTests.java').read_bytes()).hexdigest(),'probe_source_sha256':hashlib.sha256((B/'source/TlsBoundaryProbe.java').read_bytes()).hexdigest(),'passed_assertions':r.stdout.decode().count('PASS '),'network':'literal127.0.0.1 only; random local ports','live_cluster_requests':0,'Kafka_protocol_requests':0,'private_keys':'Temporary local synthetic PKCS12 fixtures, removed by TemporaryDirectory; not exported','limitations':'Production main fixed host not invoked; actual configure/trust/observe/classifier methods exercised. Client empty-SNI contract and successful server-session empty SNI asserted.'},indent=2)+'\n')
 if r.returncode:raise SystemExit(r.returncode)
