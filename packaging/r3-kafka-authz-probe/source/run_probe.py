"""Disabled candidate supervisor. Network calls exist only in the reviewed child protocol probe.
Do not execute during offline preparation; the future profile must be explicitly armed.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import time

ROOT = Path('/probe')
CA = Path('/credentials/cluster-ca/ca.crt')
EVIDENCE = Path('/evidence')
ACTIVE_PROCESS = None
PHASES = ('positive_before', 'negative', 'positive_after')
OUTCOMES = {'OWN_METADATA_OK','FOREIGN_DESCRIBE_DENIED','FOREIGN_DESCRIBE_ALLOWED','DESCRIBE_CONFIGS_OK','DESCRIBE_CONFIGS_DENIED','INPUT_INVALID','TLS_FAILURE','TIMEOUT','OTHER_AUTHENTICATION_FAILURE','UNCLASSIFIED_FAILURE','METADATA_MISMATCH','OTHER_AUTHORIZATION_FAILURE','CONFIG_RESPONSE_MISMATCH','OWN_CONTROL_FAILED'}

class Stop(Exception):
    pass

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
    expected = {'KafkaAuthorizationProbe.java', 'run_probe.py', 'log4j2.properties'}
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

def child_phase(kind, phase, role, supplied_password, sdk_version, address, deadline):
    global ACTIVE_PROCESS
    remaining = deadline - time.monotonic()
    if remaining < 3:
        raise Stop('OVERALL_DEADLINE')
    end = time.monotonic() + min(20, remaining - 2)
    command = ['java', '-Xms32m', '-Xmx128m', '-XX:MaxMetaspaceSize=128m',
               '-XX:ReservedCodeCacheSize=32m', '-XX:ActiveProcessorCount=1',
               '-Djava.io.tmpdir=/tmp', '-Dlog4j2.configurationFile=file:/probe/log4j2.properties',
               '-Dlog4j2.statusLoggerLevel=OFF', '--source', '17', '--class-path', '/opt/kafka/libs/*',
               '/probe/KafkaAuthorizationProbe.java', kind, phase, role, sdk_version, address]
    # No credentials in argv/environment/config files. Only this anonymous stdin
    # pipe carries the selected password. JVM options from the parent are removed.
    child_env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': '/tmp', 'LANG': 'C.UTF-8'}
    if 'JAVA_HOME' in os.environ:
        child_env['JAVA_HOME'] = os.environ['JAVA_HOME']
    previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT})
    try:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True, env=child_env)
        ACTIVE_PROCESS = process
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
    streams = selectors.DefaultSelector()
    output = bytearray()
    error_count = 0
    try:
        process.stdin.write(supplied_password)
        process.stdin.close()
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
                    error_count += len(chunk)  # Discard SDK text, never retain it.
                    if error_count > 65536:
                        raise Stop('OUTPUT_LIMIT')
        code = process.wait(timeout=max(.01, end - time.monotonic()))
        event = strict_json(output)
        if set(event) != {'schema','case','phase','outcome','peer_ip','rpc_start_attempts','topic_value_bytes'} or event['schema']!='kaas-r3-authz-phase/v1' or event['case']!=kind or event['phase']!=phase or event['outcome'] not in OUTCOMES:
            raise Stop('INVALID_PHASE_RESULT')
        if type(event['rpc_start_attempts']) is not int or not 0<=event['rpc_start_attempts']<=5 or type(event['topic_value_bytes']) is not int or event['topic_value_bytes']!=0 or event['peer_ip'] not in ['none',address]:
            raise Stop('INVALID_PHASE_ACCOUNTING')
        expected_code=0 if event['outcome'] in ['OWN_METADATA_OK','DESCRIBE_CONFIGS_OK','FOREIGN_DESCRIBE_ALLOWED'] else (20 if event['outcome'] in ['FOREIGN_DESCRIBE_DENIED','DESCRIBE_CONFIGS_DENIED'] else 21)
        if code!=expected_code or time.monotonic()>deadline:raise Stop('PHASE_EXIT_OR_DEADLINE')
        event['sdk_stderr_bytes_discarded']=error_count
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

def backend(pin):
    import ipaddress
    if not isinstance(pin,dict) or set(pin)!={'address','pod_uid','service_uid','observed_epoch'}:raise Stop('PIN_SHAPE')
    try:address=ipaddress.IPv4Address(pin['address'])
    except (ValueError,TypeError):raise Stop('PIN_ADDRESS') from None
    if str(address)!=pin['address'] or not any(address in ipaddress.IPv4Network(n) for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):raise Stop('PIN_ADDRESS')
    for key in ['pod_uid','service_uid']:
        if not isinstance(pin[key],str) or not re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',pin[key]):raise Stop('PIN_UID')
    if type(pin['observed_epoch'])is not int or not -5<=time.time()-pin['observed_epoch']<=300:raise Stop('PIN_AGE')
    return pin['address']

def main():
    started=time.monotonic();deadline=started+90
    r={'schema':'kaas-r3-authz-result/v1','status':'INCONCLUSIVE','reason':'DISABLED','events':[],'topic_value_bytes':0,'phase_start_attempted':False};code=100
    passwords={}
    try:
        raw=file_bytes(ROOT/'profile.json',16384);p=strict_json(raw)
        if p.get('execution_enabled') is not True or p.get('deployment_enabled') is not True:raise Stop('DISABLED')
        approval=os.environ.get('R3_AUTHZ_APPROVED_PROFILE_SHA256','')
        if not re.fullmatch(r'[0-9a-f]{64}',approval) or hashlib.sha256(raw).hexdigest()!=approval:raise Stop('APPROVAL')
        if p.get('case') not in ['R3-02-META','R3-02-ADMIN'] or p.get('deletion_enabled') is not False or p.get('external_notifications_enabled') is not False or p.get('protected_jobs_suspended') is not True:raise Stop('SCOPE')
        if p.get('runtime_image_reference')!='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a':raise Stop('IMAGE')
        if not isinstance(p.get('source_resource_commit'),str) or not re.fullmatch(r'[0-9a-f]{40}',p['source_resource_commit']) or not isinstance(p.get('authorization_reference'),str) or not p['authorization_reference']:raise Stop('AUTHORITY')
        if not isinstance(p.get('run_id'),str) or not re.fullmatch(r'r3-(?:meta|admin)-[a-z0-9-]{1,40}',p['run_id']):raise Stop('RUN_ID')
        a,b=p.get('window_start_epoch'),p.get('window_end_epoch')
        if type(a)is not int or type(b)is not int or not a<=time.time()<b or not 0<b-a<=600:raise Stop('WINDOW')
        deadline=min(deadline,started+b-time.time());address=backend(p.get('backend_pin'))
        kind=p['case'][6:]
        if kind=='ADMIN' and p.get('observer_provisioned_and_approved') is not True:raise Stop('OBSERVER_NOT_READY')
        if p.get('expected_sdk_jar_sha256')!='5f13fa84c366c1b20388aadfea9b0539654563bc90bcacd2515c849e8d37e669' or hashlib.sha256(file_bytes(Path('/opt/kafka/libs/kafka-clients-4.2.1.redhat-00003.jar'),16777216)).hexdigest()!=p['expected_sdk_jar_sha256']:raise Stop('SDK_DRIFT')
        lock=source_lock();ca=file_bytes(Path('/credentials/cluster-ca/ca.crt'),131072)
        if hashlib.sha256(ca).hexdigest()!=p.get('cluster_ca_sha256'):raise Stop('CA_DRIFT')
        for role in (['tenant'] if kind=='META' else ['tenant','observer']):
            value=bytearray(file_bytes(Path('/credentials')/role/'password',4096))
            if not value or any(c in value for c in [0,10,13]):raise Stop('CREDENTIAL_INPUT')
            passwords[role]=value
        r.update(case=p['case'],run_id=p['run_id'],source_resource_commit=p['source_resource_commit'],profile_sha256=approval,source_lock_sha256=lock,backend_pin=p['backend_pin'])
        for phase in PHASES:
            backend(p['backend_pin'])
            if file_bytes(Path('/credentials/cluster-ca/ca.crt'),131072)!=ca:raise Stop('CA_CHANGED')
            role='observer' if kind=='ADMIN' and phase!='negative' else 'tenant'
            if file_bytes(Path('/credentials')/role/'password',4096)!=passwords[role]:raise Stop('CREDENTIAL_CHANGED')
            r['phase_start_attempted']=True
            e=child_phase(kind,phase,role,passwords[role],'4.2.1.redhat-00003',address,deadline);r['events'].append(e)
            expected=('FOREIGN_DESCRIBE_DENIED' if kind=='META' else 'DESCRIBE_CONFIGS_DENIED') if phase=='negative' else ('OWN_METADATA_OK' if kind=='META' else 'DESCRIBE_CONFIGS_OK')
            if e['outcome']!=expected:
                if phase=='negative' and e['outcome'] in ['FOREIGN_DESCRIBE_ALLOWED','DESCRIBE_CONFIGS_OK']:r['status']='FAIL'
                raise Stop('UNEXPECTED_SUCCESS_OR_WRONG_LAYER')
            count=5 if kind=='ADMIN' and phase=='negative' else 4
            if e['peer_ip']!=address or e['rpc_start_attempts']!=count:raise Stop('PEER_OR_RPC_MISMATCH')
        if time.monotonic()>=deadline:raise Stop('DEADLINE')
        r.update(status='AUTHORIZATION_BOUNDARY_OBSERVED',reason='EXACT_RESOURCE_TYPED_DENIAL_AND_PAIRED_CONTROLS');code=0
    except Stop as e:r['reason']=e.args[0]
    except Exception:r['reason']='LOCAL_OR_UNCLASSIFIED_ERROR'
    finally:
        for value in passwords.values():value[:]=b'\0'*len(value)
    r['elapsed_ms']=round((time.monotonic()-started)*1000)
    data=(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n').encode()
    if len(data)>3072:raise Stop('RESULT_SIZE')
    atomic_evidence('result.json',data);termination_evidence(data)
    if code==0 and time.monotonic()>=deadline:raise Stop('FINAL_DEADLINE')
    print(data.decode(),end='',flush=True);return code

def external_stop(signum,frame):
    if ACTIVE_PROCESS is not None:kill_group(ACTIVE_PROCESS)
    raise Stop('EXTERNAL_STOP')
if __name__=='__main__':
    signal.signal(signal.SIGTERM,external_stop);signal.signal(signal.SIGINT,external_stop)
    try:code=main()
    except BaseException:
        print('{"schema":"kaas-r3-authz-result/v1","status":"INCONCLUSIVE","reason":"FINALIZATION_OR_STOP"}',flush=True);code=101
    raise SystemExit(code)
