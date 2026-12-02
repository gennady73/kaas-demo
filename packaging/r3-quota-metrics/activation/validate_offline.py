#!/usr/bin/env python3
"""Local manifest/render checks only. Never contacts Kubernetes or executes workloads."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import yaml

HERE = Path(__file__).resolve().parent

def load(path):
    return yaml.safe_load((HERE / path).read_text())

def render(folder):
    result = subprocess.run(['oc', 'kustomize', str(folder)], check=True, capture_output=True, text=True)
    return list(yaml.safe_load_all(result.stdout))

def keyed(objects):
    return {(o['kind'], o['metadata']['namespace'], o['metadata']['name']): o for o in objects}

def apply_guard(obj, operations):
    obj = copy.deepcopy(obj)
    for op in operations:
        parts = op['path'].strip('/').split('/')
        parent = obj
        for part in parts[:-1]:
            parent = parent[part]
        if op['op'] == 'test':
            if parent[parts[-1]] != op['value']:
                raise ValueError('guard rejected drift')
        else:
            assert op['op'] == 'replace'
            parent[parts[-1]] = copy.deepcopy(op['value'])
    return obj

def main():
    selection = load('selection.disabled.json')
    for flag in ['deployment_enabled','execution_enabled','tests_enabled','automatic_sync_enabled','prune_enabled','deletion_enabled','external_notifications_enabled','fallback_restart_authorized']:
        assert selection[flag] is False
    assert selection['client_jobs_must_remain_suspended'] is True
    observed = load('source-snapshots/owning-application.observed.json')
    forward = load('forward/application.yaml.disabled')
    rollback = load('rollback/application.yaml.disabled')
    assert rollback['spec'] == observed['spec']
    assert forward['spec']['source']['targetRevision'] == selection['source_commit']
    assert rollback['spec']['source']['targetRevision'] == selection['rollback_commit']
    expected = copy.deepcopy(observed['spec'])
    expected['source'] = forward['spec']['source']
    assert expected == forward['spec']
    for field in ['repoURL','path']:
        assert forward['spec']['source'][field] == rollback['spec']['source'][field]
    assert 'automated' not in forward['spec']['syncPolicy']
    assert forward['spec']['syncPolicy']['syncOptions'] == ['FailOnSharedResource=true']
    operations = load('forward/application-source.patch.json.disabled')
    back = load('rollback/application-source.patch.json.disabled')
    changed = apply_guard(observed, operations)
    assert changed['spec'] == forward['spec']
    assert apply_guard(changed, back) == observed
    rejected = []
    for label, obj, ops in [('uid', copy.deepcopy(observed), operations), ('spec',copy.deepcopy(observed),operations), ('rollback-spec',copy.deepcopy(changed),back)]:
        if label == 'uid':
            obj['metadata']['uid'] = 'changed-owner'
        else:
            obj['spec']['project'] = 'changed-project'
        try:
            apply_guard(obj, ops)
        except ValueError:
            rejected.append(label)
        else:
            raise AssertionError('drift accepted')
    baseline = keyed(render(HERE/'source-snapshots/baseline'))
    restored = keyed(render(HERE/'source-snapshots/rollback'))
    assert baseline == restored
    with tempfile.TemporaryDirectory(prefix='r3-05-render-') as temp:
        work = Path(temp)
        for file in (HERE/'source-snapshots/baseline').iterdir():
            (work/file.name).write_bytes(file.read_bytes())
        kustomization = yaml.safe_load((work/'kustomization.yaml').read_text())
        kustomization['patches'] = forward['spec']['source']['kustomize']['patches']
        (work/'kustomization.yaml').write_text(yaml.safe_dump(kustomization))
        rendered = keyed(render(work))
        assert set(rendered) == set(baseline)
        assert sorted(k[0] for k in rendered) == ['ConfigMap','PodMonitor']
        cm = ('ConfigMap','kaas-kafka','kaas-dev-r3-jmx-metrics')
        desired = copy.deepcopy(baseline)
        desired[cm]['data']['metrics.yml'] = (HERE.parent/'candidate/metrics.yml.proposed').read_text()
        assert rendered == desired
        digest = hashlib.sha256(rendered[cm]['data']['metrics.yml'].encode()).hexdigest()
        assert digest == selection['rule_sha256']
        # The pinned inline test must fail if its source ConfigMap drifts.
        source_cm = yaml.safe_load((work/'metrics-configmap.yaml.disabled').read_text())
        source_cm['data']['metrics.yml'] += '# source drift\n'
        (work/'metrics-configmap.yaml.disabled').write_text(yaml.safe_dump(source_cm))
        drift = subprocess.run(['oc','kustomize',str(work)],capture_output=True,text=True)
        assert drift.returncode != 0
    evidence = HERE/'evidence'
    evidence.mkdir(exist_ok=True)
    for name, resources in [('baseline',baseline),('forward',rendered),('rollback',restored)]:
        (evidence/f'{name}.rendered.yaml.disabled').write_text(yaml.safe_dump_all(list(resources.values()),sort_keys=False))
    result = {'status':'PASS_OFFLINE_ONLY','source_commit':selection['source_commit'],'rollback_commit':selection['rollback_commit'],'resource_count':2,'changed_resource_count':1,'changed_field':'ConfigMap/kaas-kafka/kaas-dev-r3-jmx-metrics data.metrics.yml','podmonitor_unchanged':True,'rollback_exact':True,'guard_drift_rejected':rejected+['source-configmap-render'],'rule_sha256':digest,'all_gates_disabled':True,'cluster_requests':0,'live_tests':0,'installed_argocd_renderer_validated':False,'installed_vendor_reload_validated':False,'command':'python3 packaging/r3-quota-metrics/activation/validate_offline.py','client_version':subprocess.check_output(['oc','version','--client','-o','json'],text=True)}
    (evidence/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    fingerprints = {str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.rglob('*')) if p.is_file() and p.name != 'sha256.json'}
    (evidence/'sha256.json').write_text(json.dumps(fingerprints,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='client_version'},indent=2))

if __name__ == '__main__':
    main()
