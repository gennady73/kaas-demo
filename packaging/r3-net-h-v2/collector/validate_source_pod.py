"""Pure metadata/OVSDB guards; no import-time I/O, credentials, clients or execution."""
import re

class InvalidSource(ValueError):
    pass

def validate_source_pod(pod, *, namespace, node, labels, job_uid):
    """Handle omitted false scalar API defaults without relaxing token/identity guards."""
    meta, spec = pod['metadata'], pod['spec']
    if meta['namespace'] != namespace or spec['nodeName'] != node:
        raise InvalidSource('placement')
    if not any(o.get('kind') == 'Job' and o.get('uid') == job_uid
               for o in meta.get('ownerReferences', [])):
        raise InvalidSource('owner')
    if any(meta.get('labels', {}).get(k) != v for k, v in labels.items()):
        raise InvalidSource('labels')
    # Kubernetes scalar bool fields omit false during JSON serialization.
    for field in ['hostNetwork', 'hostPID', 'hostIPC']:
        if spec.get(field, False) is not False:
            raise InvalidSource(field)
    # This pointer field has different semantics: absent can inherit enabled mounting.
    if spec.get('automountServiceAccountToken') is not False:
        raise InvalidSource('automountServiceAccountToken')
    if any('secret' in volume or 'projected' in volume or 'hostPath' in volume
           for volume in spec.get('volumes', [])):
        raise InvalidSource('credential_or_host_mount')
    return meta['uid']

def ovsdb_uuids(value):
    """Normalize actual OVSDB singleton/set encoding, retaining UUID identity."""
    values = value[1] if isinstance(value, list) and len(value) == 2 and value[0] == 'set' else [value]
    result = []
    for item in values:
        if (not isinstance(item, list) or len(item) != 2 or item[0] != 'uuid'
                or not isinstance(item[1], str)
                or not re.fullmatch(r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}', item[1])):
            raise InvalidSource('OVSDB_UUID_encoding')
        result.append(item[1])
    return result

def resolve_stage_hint(hint, current_uuids):
    """Map an observed abbreviated SB stage hint only when unique in the NB snapshot."""
    if not isinstance(hint, str) or len(hint) < 8 or not re.fullmatch(r'[a-f0-9-]{8,36}', hint):
        raise InvalidSource('stage_hint_shape')
    candidates = set(value for value in current_uuids if value.startswith(hint))
    if len(candidates) != 1:
        raise InvalidSource('stage_hint_not_unique')
    return candidates.pop()
