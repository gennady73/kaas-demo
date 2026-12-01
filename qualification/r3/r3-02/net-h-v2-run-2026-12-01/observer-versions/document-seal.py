from pathlib import Path
import json,hashlib,shutil,datetime,re,subprocess
G=Path('/home/gunger/Projects/kaas-solution/kaas-demo');R=G.parent;O=G/'qualification/r3/r3-02/net-h-v2-run-2026-12-01'
def load(p):return json.loads(p.read_text())
def put(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c=load(O/'conclusion.json');assert c['status']=='PASS_SCOPED_NET_H'
assert load(O/'protected-jobs-before.json')==load(O/'protected-jobs-close.json')
for f in Path('/tmp/kaas-net-h-v2-20261201').glob('*.py'):shutil.copyfile(f,O/'observer-versions'/f.name)
put(O/'observer-versions/manifest.json',{f.name:sha(f)for f in sorted((O/'observer-versions').glob('*.py'))})
(O/'README.md').write_text('''# NET-H v2 actual result capsule

One revised bounded permitted/forbidden/permitted TCP sequence from published package fb957648dafdb0cb7b93b32507afa81fe11ec2a8. Frozen runtime observer remains4086809. All observations and installed OVN/OpenFlow joins retained, zero Kafka protocol or application writes. Canonical stdout/termination/PodUID/image/profile/source checks and normal exit checked per phase. No automatic retry; original inconclusive v1 capsule unchanged.

conclusion.json and enforcement-join.json bound the claim to the selected ordinary same-worker/default-network source/sink policy path. Rule replay uses representative SYN45000 and actual source IP/MAC/ofport; it is not packet capture/actual ephemeral source port, counter attribution or packet generation. A paired-control timeout alone is not accepted.

Exact18previous JobUID/RV/suspend/active preserved; three new terminalJobs suspended, total21named qualification Jobs held. No explicitdelete/prune/cleanup, notification, credentials exported or producer/consumer action. Profiles were ephemeral authorized copies; source packages remain disabled. Credential-bearing memfd session closed before seal. At least7daycustody/shared-workspace exactsecondcopy; same workspace is not independent failure-domain backup. Source SB-row postcompletion absence is preserved; source allow uses exact captured full policy predicate and physical cookie, while destination deny uses a fresh SB/NB stage-hint join. No source SB row is fabricated. Local/unpublished at acquisition, no next case armed. C0 source/artifact assessment, not independent reviewer or fullrelease acceptance.
''')
files={str(f.relative_to(O)):sha(f)for f in sorted(O.rglob('*'))if f.is_file()and f.name!='artifact-manifest.json'}
for f in O.rglob('*'):
 if not f.is_file():continue
 for pattern in [rb'sha256~[A-Za-z0-9_-]{20,}',rb'(?i)Bearer\s+[A-Za-z0-9_.-]{20,}',rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----']:
  assert not re.search(pattern,f.read_bytes()),str(f)
put(O/'artifact-manifest.json',{'status':'SEALED_SCOPED_NET_H_V2_PASS','package_commit':c['package_commit'],'runtime_source_commit':c['runtime_source_commit'],'files':files})
C=R/'docs/reviews/r3-net-h-v2-pass-2026-12-01';shutil.copytree(O,C)
assert {str(f.relative_to(O)):sha(f)for f in O.rglob('*')if f.is_file()}=={str(f.relative_to(C)):sha(f)for f in C.rglob('*')if f.is_file()}
join=load(O/'enforcement-join.json');target=load(O/'target-before.json');phases=c['phase_outcomes'];rows='\n'.join('| '+x['role']+' | '+x['outcome']+' | '+str(x['client_elapsed_ms'])+' |'for x in phases)
(G/'docs/r3-net-h-v2-result-2026-12-01.md').write_text(f'''# NET-H v2 sink network boundary — December 1, 2026

**PASS_SCOPED_NET_H.** The one authorized revised sequence from published package `fb957648dafdb0cb7b93b32507afa81fe11ec2a8` completed with paired permitted controls and an enforced forbidden-source denial. Three application-level TCP connect attempts total, one per phase; no automatic retries, application writes, Kafka protocol/HTTP requests, topic values, credential mounts or external notifications. Kernel SYN retransmissions are not counted as application attempts.

| Phase | Actual TCP result | Client milliseconds |
|---|---|---|
{rows}

First phase start to final Job completion: **{c['first_start_to_last_Job_completion_seconds']:.3f} seconds**, within the 240-second sequence budget. Same Ready sink `{target['pod_name']}`, IP `{target['address']}`, port 8443, Pod UID `{target['pod_uid']}` and Service UID throughout. Sources used its worker, ordinary restricted-v2 Pods, 25m CPU/32Mi requests and 100m CPU/64Mi limits; one active Pod maximum, no new PVC/image/namespace/RBAC. Each phase retained 5-second connect, 12-second observer, 15-second outer and 30-second Job bounds. The published 8-second post-observation hold stayed within those caps to retain interfaces for read-only trace capture.

## Enforcement evidence

Both owner-labelled controls connected; the negative source carried neither owner nor R2-client labels. Complete source/target labels, source egress policy union and sink ingress union were reviewed; no additional selecting source egress policy confounded the proposed allow. Source IP/MAC/logical-port/ofport and target binding were saved per phase.

The negative's installed source egress allow admitted TCP 8443, the trace selected the exact sink outport, and the target namespace default-deny ingress ACL dropped it. SB logical flow `{join['joined_installed_rules']['destination_ingress']['SB_UUID']}` uniquely maps through its stage hint to NB default-deny ACL `{join['joined_installed_rules']['destination_ingress']['NB_ACL_UUID']}`. Source allow maps to its actual new negative-source policy by the exact full NB ACL predicate in the captured OVN trace and matching physical-flow cookie. The later source SB-row query returned no row after source networking completed; that failed read and original collector version are preserved. No full source SB UUID/stage-hint relationship is claimed from that unavailable row, and no connection was repeated. The independent destination SB-to-NB stage-hint mapping remained available and was required. Physical OpenFlow replay ended `Datapath actions: drop`; final permitted replay output to the sink's installed ofport {join['positive_after_target_ofport']}, consistent with the actual connected control. Timeout alone was not promoted to PASS.

OVN/OVS replay used representative source TCP port 45000, actual captured Pod network identities and two explicit new conntrack zones. No packet or `--generate` argument was supplied. This is installed-rule corroboration, not packet capture, actual ephemeral-port observation, wire-count measurement or attribution of aggregate flow counters. The same version-specific primary documentation and corrected CLI forms recorded in the published NET-K review were reused; no separate compatibility claim or repeated unit suite.

## Collector correction and source identity

Published v2 packet and all fingerprints were verified before registration. The frozen TCP observer/source-lock remains at4086809; runtime profile source-resource pin records the owning packagefb95764. Actual stdout/termination agree; imageID, PodUID/downwardUID, namespace, SCC, profile/source hashes and zero restarts/normal exit checked per phase. The corrected API-default/OVSDB/stage-hint guard was reused, with its previously recorded ten passing regressions; no offline suite was rerun.

The exact18named-Job UID/resourceVersion/suspension/active guard was batched into two namespace-scoped read-only lists to bound API latency, retaining all fields and original Job scope. This collector-only optimization changes no runtime source or protection. Credential-free executed collector scripts are archived in the capsule. Memory-only credential session used the verified API CA and was closed before sealing; no Secret API read or credentials delivered to probe Pods.

## Preservation and disposition

All **21 named qualification Jobs** are suspended/active zero at close, including all four original R2 clients. The original18JobUIDs/resourceVersions are unchanged. Sink Deployment spec/generation, Ready state, Pod/Service binding and all pre-existing NetworkPolicy specs/resourceVersions stayed unchanged. Only the three new v2 SA/immutable ConfigMap/source-egress policy/Job bundles were created; cleanup/deletion/prune remains disabled. No Kafka topic data or producer/consumer test. Source packages stay disabled and no next case is armed.

The original v1 inconclusive capsule/result remains unchanged. This successful revised attempt closes the selected NET-H runtime gap and exercises the corrected collector; it does not erase the prior collector failure or prove hostile administrator/privileged/host-network/multinetwork/external-client isolation, full tenant Secret/admission isolation, durability/recovery or service release.

[Sealed capsule](../qualification/r3/r3-02/net-h-v2-run-2026-12-01/) and exact coordinator copy `docs/reviews/r3-net-h-v2-pass-2026-12-01/`; artifact receipt `docs/reviews/r3-net-h-v2-validation-2026-12-01.json`. Retain through at least {load(O/'custody.json')['retain_until_at_least_UTC']}; no automatic deletion. C0 artifact/source assessment, not independent concurrence. Acquisition result is local/unpublished.

**Three security/payload/quota items remain:** broader tenant credential/workload isolation (not claimed for the accepted trusted-owner sandbox), payload limits and quota/fairness. Recovery/no-loss, final continuity/capacity and operational/release acceptance remain separate.
''')
p=G/'qualification/r3/progress.json';d=load(p);d['revision']='0.41';sec=d['items']['R3-02']if 'items'in d else None
if sec is None:
 for v in d.values():
  if isinstance(v,dict)and 'R3-02'in v:sec=v['R3-02'];break
assert sec is not None
sec['NET_H_v2_live']={'status':'PASS_SCOPED_NET_H','result':'r3-02/net-h-v2-run-2026-12-01/conclusion.json','package_commit':c['package_commit'],'runtime_source_commit':c['runtime_source_commit'],'revised_attempts':1,'automatic_retries':0,'phase_outcomes':phases,'all_twenty_one_named_Jobs_suspended_active0':True,'original_eighteen_UID_RV_unchanged':True,'all_four_client_Jobs_unchanged':True,'deletion_enabled':False,'further_execution_enabled':False}
sec['runtime_security_qualification']='AUTH_KCA_KHOST_META_ADMIN_HCA_HHOST_NET_K_NET_H_SCOPED_PASS_SECRET_BROADER_CLAIM_OPEN';sec['remaining_runtime_subcases']=1;sec['NET_H_revised_preparation']['status']='REVISED_ATTEMPT_PASS_SOURCE_PACKAGE_REMAINS_DISABLED';d['remaining_cases']='Three security/payload/quota area items remain: broader SECRET boundary, payload R3-04, quota R3-05. NET-H v2 scoped PASS, previous inconclusive attempt preserved; all21namedJobs suspended, original18UID/RV unchanged. Broader recovery/continuity/capacity/operationalrelease separate.';d['current_environment_access']={'status':'NET_H_V2_TLS_ADMIN_SESSION_CLOSED','reference':'r3-02/net-h-v2-run-2026-12-01/session-closeout.json','sink_health':'READY_BINDING_SPEC_GENERATION_UNCHANGED','current_Job_health':'ALL21NAMED_SUSPENDED_ACTIVE0_ORIGINAL18UNCHANGED','Kafka_health':'NOT_REFRESHED_BY_SINK_ONLY_CASE','memory_only_session':'CLOSED'};put(p,d)
p=G/'docs/r3-qualification-status-2026-12-01.md';s=p.read_text();s=s.replace('Eight security cases now have scoped passing evidence: AUTH, KCA, KHOST, META, ADMIN, HCA, HHOST and NET-K.','Nine security cases now have scoped passing evidence: AUTH, KCA, KHOST, META, ADMIN, HCA, HHOST, NET-K and NET-H.').replace('**Four items remain in the security/payload/quota area.','**Three items remain in the security/payload/quota area.');s='\n'.join(line for line in s.split('\n')if not line.startswith('| NET-H —'));s=s.replace('The smallest live increment is the **revised NET-H v2 sequence**, after publication/pinning and explicit selection.','The revised NET-H v2 sequence has now passed once under separate owner authority; see the current result below. The smallest remaining zero-data work is the broader SECRET contract review if hostile Kubernetes tenant isolation is selected.').replace('It has not been deployed or run. No next case is armed.','Its source packet remains disabled; the one separately authorized revised run is complete. No next case is armed.');s+='\n## Subsequent NET-H v2 result\n\n[NET-H v2 passed](r3-net-h-v2-result-2026-12-01.md) from fb95764: connected/timeout/connected, intended source-egress allow and sink-ingress deny joined to installed OVN/OpenFlow. Three connect attempts, zero application/Kafka/HTTP writes; no repeat. All21namedJobs held/original18UIDRV unchanged; deletion disabled. Prior inconclusive evidence is retained. The earlier autonomous checkpoint and observations remain dated history. No further runtime action is enabled by this result; full release remains unqualified.\n';p.write_text(s)
receipt={'status':'PASS_STATIC_ARTIFACT_AND_COPY_VALIDATION','capsule_files':len(files),'second_copy_byte_identical':True,'source_package_and_runtime_unchanged':True,'original_NET_H_v1_capsule_unchanged':True,'old_sealed_capsule_or_client_source_changes':False,'tests_repeated':False,'runtime_case_sequences':1,'automatic_retries':0,'qualification':'PASS_SCOPED_NET_H','release_qualified':False};put(R/'docs/reviews/r3-net-h-v2-validation-2026-12-01.json',receipt)
entry=f'''\n\n## December 1 — revised NET-H v2 scoped PASS\n\n`kaas-demo/docs/r3-net-h-v2-result-2026-12-01.md`, sealed `kaas-demo/qualification/r3/r3-02/net-h-v2-run-2026-12-01/`: one revised sequence fromfb95764/frozen4086809 observer passed actual connected/timeout/connected plus intended installed sourceegressallow/sinkingressdrop join; elapsed{c['first_start_to_last_Job_completion_seconds']:.3f}s<240. OneTCPconnect perphase/zero applicationwrites,Kafka,HTTP,topicvalues,credentialmounts,retries. Corrected guard reused; earlier10regressions/15observer suites not repeated. Exact18protectedJobUIDRV guard batched via2readonlynamespaceLists, no fields weakened. All21namedJobs suspended, original18including4R2unchanged; sinkReady/spec/generation/binding and existingpolicyRV/spec preserved; onlynewv2bundles retained; deletion/prune/notificationsdisabled. OriginalNET-Hinconclusive capsule unchanged. Memorysessionclosed/no nextcase. Exactcopy `docs/reviews/r3-net-h-v2-pass-2026-12-01/`, receipt `docs/reviews/r3-net-h-v2-validation-2026-12-01.json`,7daycustody. Representativeinstalled-rule SYNreplay notpacket/counter/ephemeralportclaim, no independentreview/fullrelease. Threearea items remain SECRETbroaderclaim/payload/quota; broaderrecovery/continuity/capacity/opsrelease separate. Localunpublished.\n'''
for p in [R/'docs/project-context.md',R/'docs/validation-register.md']:
 with p.open('a')as f:f.write(entry)
print(json.dumps(receipt,indent=2))
