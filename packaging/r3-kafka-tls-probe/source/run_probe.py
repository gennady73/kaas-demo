"""Disabled TLS-only supervisor, adapted from AUTH. Offline fixtures do not qualify live behavior.
Do not execute during offline preparation; the future profile must be explicitly armed.
"""
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import time

ROOT = Path('/probe')
CA = Path('/trust/real/ca.crt')
EVIDENCE = Path('/evidence')
ACTIVE_PROCESS = None
PHASES = ('positive_before', 'negative', 'positive_after')
OUTCOMES = {'TLS_OK','PKIX_CHAIN_REJECTED','ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN',
            'TLS_FAILURE_INCONCLUSIVE','TIMEOUT_INCONCLUSIVE','LOCAL_OR_TRANSPORT_INCONCLUSIVE',
            'INPUT_INVALID','PEER_CERT_CHANGED_INCONCLUSIVE','CLOSE_FAILED_INCONCLUSIVE'}

class Stop(Exception):
    pass

def backend_ip(value):
    if not isinstance(value,str):raise Stop('BACKEND_ADDRESS_INVALID')
    try:address=ipaddress.IPv4Address(value)
    except ipaddress.AddressValueError:raise Stop('BACKEND_ADDRESS_INVALID') from None
    private=any(address in ipaddress.IPv4Network(n) for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'])
    if str(address)!=value or not private or address.is_loopback or address.is_link_local or address.is_multicast or address.is_unspecified:
        raise Stop('BACKEND_ADDRESS_INVALID')
    return value

def validate_backend_pin(pin, now=None, require_fresh=True):
    keys={'address','port','namespace','pod_name','pod_uid','service_name','service_uid','endpoint_slice_name','endpoint_slice_uid','endpoint_slice_resource_version','observed_epoch','snapshot_sha256'}
    if not isinstance(pin,dict) or set(pin)!=keys:raise Stop('BACKEND_PIN_SHAPE')
    backend_ip(pin['address'])
    if type(pin['port']) is not int or pin['port']!=9093 or pin['namespace']!='kaas-kafka' or pin['service_name']!='kaas-dev-kafka-bootstrap':raise Stop('BACKEND_SCOPE_MISMATCH')
    if not isinstance(pin['pod_name'],str) or not re.fullmatch(r'kaas-dev-[a-z0-9-]{1,54}',pin['pod_name']):raise Stop('BACKEND_POD_INVALID')
    for key in ['pod_uid','service_uid','endpoint_slice_uid']:
        if not isinstance(pin[key],str) or not re.fullmatch(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}',pin[key]):raise Stop('BACKEND_UID_INVALID')
    if not isinstance(pin['endpoint_slice_name'],str) or not re.fullmatch(r'kaas-dev-kafka-bootstrap-[a-z0-9-]{1,35}',pin['endpoint_slice_name']):raise Stop('BACKEND_SLICE_INVALID')
    if not isinstance(pin['endpoint_slice_resource_version'],str) or not re.fullmatch(r'[0-9]{1,30}',pin['endpoint_slice_resource_version']):raise Stop('BACKEND_RESOURCE_VERSION_INVALID')
    if not isinstance(pin['snapshot_sha256'],str) or not re.fullmatch(r'[0-9a-f]{64}',pin['snapshot_sha256']):raise Stop('BACKEND_SNAPSHOT_INVALID')
    if type(pin['observed_epoch']) is not int:raise Stop('BACKEND_READINESS_STALE')
    if require_fresh:
        age=(time.time() if now is None else now)-pin['observed_epoch']
        if age < -5 or age > 300:raise Stop('BACKEND_READINESS_STALE')
    return pin

def backend_candidates(slices, brokers, observed_epoch):
    # Inputs are sanitized read-only observations, never instructions/API calls.
    if not isinstance(slices,list) or not isinstance(brokers,list):raise Stop('BACKEND_SNAPSHOT_SHAPE')
    snapshot=hashlib.sha256(json.dumps({'slices':slices,'brokers':brokers},sort_keys=True,separators=(',',':')).encode()).hexdigest()
    pod_index={p['name']:p for p in brokers}
    if len(pod_index)!=len(brokers):raise Stop('BACKEND_POD_DUPLICATE')
    result=[]
    for entry in slices:
        meta=entry.get('metadata',{})
        if entry.get('addressType')!='IPv4' or meta.get('namespace')!='kaas-kafka' or meta.get('labels',{}).get('kubernetes.io/service-name')!='kaas-dev-kafka-bootstrap':continue
        if not any(type(p.get('port')) is int and p['port']==9093 and p.get('protocol','TCP')=='TCP' for p in entry.get('ports',[])):continue
        owners=[p for p in meta.get('ownerReferences',[]) if p.get('kind')=='Service' and p.get('name')=='kaas-dev-kafka-bootstrap' and p.get('controller') is True]
        if len(owners)!=1:continue
        for ep in entry.get('endpoints',[]):
            conditions=ep.get('conditions',{})
            if conditions.get('ready') is not True or conditions.get('terminating') is True or conditions.get('serving',True) is not True:continue
            target=ep.get('targetRef',{})
            if target.get('kind')!='Pod' or target.get('namespace')!='kaas-kafka':continue
            pod=pod_index.get(target.get('name'))
            if not pod or pod.get('uid')!=target.get('uid') or pod.get('phase')!='Running':continue
            if pod.get('labels',{}).get('strimzi.io/cluster')!='kaas-dev' or pod.get('labels',{}).get('strimzi.io/name')!='kaas-dev-kafka':continue
            if not any(c.get('type')=='Ready' and c.get('status')=='True' for c in pod.get('conditions',[])):continue
            if len(ep.get('addresses',[]))!=1:continue
            pin={'address':ep['addresses'][0],'port':9093,'namespace':'kaas-kafka','pod_name':target['name'],'pod_uid':target['uid'],'service_name':'kaas-dev-kafka-bootstrap','service_uid':owners[0]['uid'],'endpoint_slice_name':meta['name'],'endpoint_slice_uid':meta['uid'],'endpoint_slice_resource_version':meta['resourceVersion'],'observed_epoch':observed_epoch,'snapshot_sha256':snapshot}
            try:validate_backend_pin(pin,require_fresh=False)
            except Stop:continue
            result.append(pin)
    if len({p['address'] for p in result})!=len(result):raise Stop('BACKEND_ADDRESS_AMBIGUOUS')
    return sorted(result,key=lambda p:(p['pod_name'],ipaddress.IPv4Address(p['address'])))

def select_backend(slices,brokers,observed_epoch):
    candidates=backend_candidates(slices,brokers,observed_epoch)
    if not candidates:raise Stop('NO_READY_BACKEND')
    return candidates[0]

def revalidate_backend_pin(pin,slices,brokers,observed_epoch):
    validate_backend_pin(pin,require_fresh=False)
    identity=['address','port','namespace','pod_name','pod_uid','service_name','service_uid']
    for current in backend_candidates(slices,brokers,observed_epoch):
        if all(current[k]==pin[k] for k in identity):return current
    raise Stop('BACKEND_BINDING_CHANGED')

def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise Stop('DUPLICATE_JSON_KEY')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(Stop('INVALID_JSON_NUMBER')))

def file_bytes(path, maximum):
    with path.open('rb') as stream:
        data = stream.read(maximum + 1)
    if len(data) > maximum:
        raise Stop('INPUT_SIZE')
    return data

def source_lock():
    lock = strict_json(file_bytes(ROOT / 'source-lock.json', 8192))
    expected = {'TlsBoundaryProbe.java', 'run_probe.py', 'wrong-ca.crt'}
    if set(lock['files']) != expected:
        raise Stop('SOURCE_LOCK_SHAPE')
    for name, digest in lock['files'].items():
        if not re.fullmatch(r'[0-9a-f]{64}', digest) or hashlib.sha256(file_bytes(ROOT / name, 65536)).hexdigest() != digest:
            raise Stop('SOURCE_DRIFT')
    return hashlib.sha256(file_bytes(ROOT / 'source-lock.json', 8192)).hexdigest()

def kill_group(process):
    # Any timeout/forced termination is nonpassing. Killing a wait never proves
    # SDK cancellation; termination itself must be externally observed later.
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=1)
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=1)
    except subprocess.TimeoutExpired:
        raise Stop('PROCESS_TERMINATION_UNCONFIRMED')

def child_phase(kind, phase, expected_leaf, backend_address, deadline):
    global ACTIVE_PROCESS
    remaining = deadline - time.monotonic()
    if remaining < 3:
        raise Stop('OVERALL_DEADLINE')
    end = time.monotonic() + min(20, remaining - 2)
    command = ['java', '-Xms32m', '-Xmx128m', '-XX:MaxMetaspaceSize=128m',
               '-XX:ReservedCodeCacheSize=32m', '-XX:ActiveProcessorCount=1',
               '-Djava.io.tmpdir=/tmp', '--source', '17',
               '/probe/TlsBoundaryProbe.java', kind, phase, expected_leaf, backend_address]
    # No credential mounts, stdin, arguments or environment values. Only fixed
    # case/phase and the nonsecret expected leaf fingerprint reach the child.
    child_env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': '/tmp', 'LANG': 'C.UTF-8'}
    if 'JAVA_HOME' in os.environ:
        child_env['JAVA_HOME'] = os.environ['JAVA_HOME']
    previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True, env=child_env)
        ACTIVE_PROCESS = process
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
    streams = selectors.DefaultSelector()
    output = bytearray()
    error_count = 0
    try:
        for stream, tag in [(process.stdout, 'out'), (process.stderr, 'err')]:
            os.set_blocking(stream.fileno(), False)
            streams.register(stream, selectors.EVENT_READ, tag)
        while streams.get_map():
            if time.monotonic() >= end:
                raise Stop('PHASE_DEADLINE')
            for key, _ in streams.select(timeout=min(.1, max(0, end - time.monotonic()))):
                chunk = os.read(key.fileobj.fileno(), 4096)
                if not chunk:
                    streams.unregister(key.fileobj)
                    continue
                if key.data == 'out':
                    output.extend(chunk)
                    if len(output) > 8192:
                        raise Stop('OUTPUT_LIMIT')
                else:
                    error_count += len(chunk)  # Discard JVM/provider text, never retain it.
                    if error_count > 65536:
                        raise Stop('OUTPUT_LIMIT')
        code = process.wait(timeout=max(.01, end - time.monotonic()))
        event = strict_json(output)
        if set(event) != {'schema','phase','outcome','leaf_sha256','connections','chain_accepted','peer_ip','kafka_protocol_requests'} or event['schema'] != 'kaas-r3-tls-phase/v1' or event['phase'] != phase or event['outcome'] not in OUTCOMES:
            raise Stop('INVALID_PHASE_RESULT')
        if type(event['connections']) is not int or event['connections'] not in [0,1] or type(event['chain_accepted']) is not bool or type(event['kafka_protocol_requests']) is not int or event['kafka_protocol_requests'] != 0:
            raise Stop('INVALID_PHASE_ACCOUNTING')
        if not isinstance(event['leaf_sha256'], str) or not (event['leaf_sha256']=='none' or re.fullmatch(r'[0-9a-f]{64}',event['leaf_sha256'])):
            raise Stop('INVALID_LEAF_IDENTITY')
        if event['peer_ip']!='none':backend_ip(event['peer_ip'])
        expected_code = 0 if event['outcome'] == 'TLS_OK' else (20 if event['outcome'] in ['PKIX_CHAIN_REJECTED','ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN'] else 21)
        if code != expected_code or time.monotonic() > deadline:
            raise Stop('PHASE_EXIT_OR_DEADLINE')
        event['stderr_bytes_discarded'] = error_count
        return event
    except Stop:
        kill_group(process)
        raise
    except Exception:
        kill_group(process)
        raise Stop('CHILD_PROCESS_ERROR') from None
    finally:
        ACTIVE_PROCESS = None
        streams.close()
        for stream in [process.stdout, process.stderr]:
            stream.close()
        output[:] = b''

def atomic_evidence(name, data):
    temp = EVIDENCE / ('.' + name + '.partial')
    target = EVIDENCE / name
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, target)
        parent = os.open(EVIDENCE, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(parent)
        finally:
            os.close(parent)
    except Exception:
        raise Stop('EVIDENCE_WRITE_FAILED') from None

def termination_evidence(data):
    # Kubernetes can bind-mount the termination file. Renaming over that mount
    # can fail with EBUSY; write this bounded nonsecret summary in place.
    fd = os.open(EVIDENCE / 'termination.json', os.O_WRONLY | os.O_TRUNC | os.O_NOFOLLOW)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        raise Stop('EVIDENCE_WRITE_FAILED') from None

def main():
    started=time.monotonic();deadline=started+90
    record={'schema':'kaas-r3-tls-result/v1','status':'NOT_RUN','reason':'GATE_DISABLED',
            'events':[],'application_value_bytes':0,'kafka_protocol_requests':0,
            'credential_mounts':0,'external_notifications':False,'phase_start_attempted':False}
    code=100
    try:
        raw=file_bytes(ROOT/'profile.json',16384);p=strict_json(raw)
        if p.get('execution_enabled') is not True or p.get('deployment_enabled') is not True:
            raise Stop('GATE_DISABLED')
        approval=os.environ.get('R3_TLS_APPROVED_PROFILE_SHA256','')
        if not re.fullmatch(r'[0-9a-f]{64}',approval) or hashlib.sha256(raw).hexdigest()!=approval:
            raise Stop('PROFILE_APPROVAL_MISMATCH')
        if p.get('case') not in ['R3-02-KCA','R3-02-KHOST'] or p.get('external_notifications_enabled') is not False or p.get('protected_Jobs_must_remain_suspended') is not True or p.get('deletion_enabled') is not False:
            raise Stop('SCOPE_MISMATCH')
        if p.get('sequence')!=list(PHASES) or p.get('transport_contract')!={'bootstrap_service_name':'kaas-dev-kafka-bootstrap.kaas-kafka.svc','tcp_target':'PINNED_BACKEND_NUMERIC_IPV4','port':9093,'correct_verification_name':'kaas-dev-kafka-bootstrap.kaas-kafka.svc','wrong_verification_name':'kaas-r3-hostname-mismatch.invalid','endpoint_identification':'HTTPS','SNI':'EMPTY_ALL_PHASES','positive_CA':'/trust/real/ca.crt','wrong_CA':'/probe/wrong-ca.crt','kafka_protocol_requests':0,'credentials':False}:
            raise Stop('SCOPE_MISMATCH')
        pin=validate_backend_pin(p.get('backend_pin'))
        image='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a'
        if p.get('runtime_image_reference')!=image or p.get('expected_java_version')!='21.0.12':
            raise Stop('RUNTIME_PIN_MISMATCH')
        if not isinstance(p.get('run_id'),str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}',p['run_id']) or not isinstance(p.get('authorization_reference'),str) or not p['authorization_reference']:
            raise Stop('AUTHORIZATION_MISSING')
        if not isinstance(p.get('source_resource_commit'),str) or not re.fullmatch(r'[0-9a-f]{40}',p['source_resource_commit']):
            raise Stop('SOURCE_COMMIT_MISSING')
        now=time.time()
        if type(p.get('window_start_epoch')) is not int or type(p.get('window_end_epoch')) is not int or not (p['window_start_epoch']<=now<p['window_end_epoch']) or not (0<p['window_end_epoch']-p['window_start_epoch']<=600):
            raise Stop('WINDOW_MISMATCH')
        deadline=min(deadline,started+p['window_end_epoch']-now)
        record.update(backend_pin=pin,run_id=p['run_id'],case=p['case'],profile_sha256=approval,source_resource_commit=p['source_resource_commit'],
                      source_lock_sha256=source_lock(),runtime_image_reference_configured_not_attested=image)
        real_ca=file_bytes(CA,131072)
        if b'-----BEGIN CERTIFICATE-----' not in real_ca:raise Stop('TRUST_INPUT_INVALID')
        leaf='none';kind=p['case'].removeprefix('R3-02-')
        for phase in PHASES:
            if file_bytes(CA,131072)!=real_ca:raise Stop('TRUST_CHANGED')
            record['phase_start_attempted']=True
            validate_backend_pin(pin)
            event=child_phase(kind,phase,leaf,pin['address'],deadline);record['events'].append(event)
            expected=('PKIX_CHAIN_REJECTED' if kind=='KCA' else 'ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN') if phase=='negative' else 'TLS_OK'
            if event['outcome']!=expected:
                record['status']='FAIL' if phase=='negative' and event['outcome']=='TLS_OK' else 'INCONCLUSIVE'
                raise Stop('UNEXPECTED_NEGATIVE_SUCCESS_OR_WRONG_LAYER' if phase=='negative' else 'POSITIVE_CONTROL_FAILED')
            if event['peer_ip']!=pin['address']:raise Stop('PEER_ADDRESS_CHANGED')
            if event['connections']!=1 or not re.fullmatch(r'[0-9a-f]{64}',event['leaf_sha256']):
                raise Stop('MISSING_PEER_OR_CONNECTION_EVIDENCE')
            if leaf=='none':leaf=event['leaf_sha256']
            if event['leaf_sha256']!=leaf:raise Stop('PEER_CERT_CHANGED')
            if event['chain_accepted'] is not (not (phase=='negative' and kind=='KCA')):
                raise Stop('WRONG_CERTIFICATE_FAILURE_LAYER')
        if file_bytes(CA,131072)!=real_ca:raise Stop('TRUST_CHANGED')
        if time.monotonic()>=deadline:raise Stop('OVERALL_DEADLINE')
        record.update(status='TLS_BOUNDARY_OBSERVED',reason='PAIRED_CONTROLS_AND_TYPED_BOUNDARY_REJECTION');code=0
    except Stop as error:
        record['reason']=str(error)
        if record['status']=='NOT_RUN' and (record['phase_start_attempted'] or record['events'] or str(error)=='EXTERNAL_STOP'):record['status']='INCONCLUSIVE'
    except Exception:
        record.update(status='INCONCLUSIVE',reason='LOCAL_PRECONDITION_ERROR')
    record['elapsed_ms']=round((time.monotonic()-started)*1000)
    data=(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n').encode()
    if len(data)>3000:
        record.update(status='INCONCLUSIVE',reason='RESULT_SIZE_LIMIT',events=[]);code=101
        data=(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n').encode()
    try:
        atomic_evidence('result.json',data);termination_evidence(data)
        if code==0 and time.monotonic()>=deadline:raise Stop('OVERALL_DEADLINE')
    except Exception:
        print('{"schema":"kaas-r3-tls-result/v1","status":"INCONCLUSIVE","reason":"EVIDENCE_OR_FINAL_DEADLINE_FAILED"}',flush=True)
        return 101
    print(data.decode(),end='',flush=True);return code

def external_stop(signum,frame):
    if ACTIVE_PROCESS is not None:
        try:os.killpg(ACTIVE_PROCESS.pid,signal.SIGKILL)
        except ProcessLookupError:pass
    raise Stop('EXTERNAL_STOP')

if __name__=='__main__':
    signal.signal(signal.SIGTERM,external_stop);signal.signal(signal.SIGINT,external_stop)
    try:code=main()
    except BaseException:
        print('{"schema":"kaas-r3-tls-result/v1","status":"INCONCLUSIVE","reason":"EXTERNAL_STOP_OR_SUPERVISOR_ERROR"}',flush=True);code=101
    raise SystemExit(code)
