"""One-shot recovery orchestration. An injected port owns all external effects.

Default CLI never constructs that port: live execution requires an explicit
approval matching the disabled profile hash and target Pod UID.
"""
import json,os,time
from pathlib import Path
from audit import audit_phase,check_plan,plan_hash,uint

def require(x,reason):
    if not x:raise ValueError(reason)

def same_identity(before,after,allow_restart=False):
    require(set(before['brokers'])==set(after['brokers']),'broker set changed')
    for name,b in before['brokers'].items():
        a=after['brokers'][name]
        for k in ['uid','node','node_uid','image','pvc_uid','pv_uid','volume_hash']:
            require(a[k]==b[k],k+' changed')
        if a['container_ready']:require(a['image_id']==b['image_id'],'running image digest changed')
        delta=uint(a['restarts'])-uint(b['restarts'])
        expected=1 if allow_restart and name=='kaas-dev-dual-role-1'else 0
        require(0<=delta<=expected,'unexpected restart')
        if name!='kaas-dev-dual-role-1' or not allow_restart:require(a['container_id']==b['container_id'],'unexpected container replacement')
    for name,state in before['jobs'].items():require(after['jobs'].get(name)==state,'preexisting Job changed')
    require(before['configuration']==after['configuration'],'configuration changed')

def healthy(s):return s['ready'] is True and s['active_jobs']==0

class Coordinator:
    def __init__(self,port,directory,clock=time.monotonic,sleep=time.sleep):
        self.port=port;self.out=Path(directory);self.clock=clock;self.sleep=sleep;self.events=[];self.fault_attempts=0;self.started=clock();self.t0=None;self.deadline_wall=None
    def event(self,name,**fields):
        row={'event':name,'monotonic_seconds':self.clock(),'wall_unix_seconds':time.time(),**fields};self.events.append(row)
        with (self.out/'events.jsonl').open('a')as f:f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
    def bound(self):
        if self.deadline_wall is not None:require(time.time()<=self.deadline_wall,'approved window expired')
        require(self.clock()-self.started<=1200,'whole window exhausted')
        if self.t0 is not None:require(self.clock()-self.t0<=900,'recovery observation bound exhausted')
    def run(self,profile,approval):
        require(not self.events and not (self.out/'events.jsonl').exists(),'coordinator already used; no replay')
        result={'status':'INCOMPLETE_NOT_EXECUTED','fault_attempts':0,'runtime_acceptance':'NOT_ASSESSED'}
        try:
            require(approval.get('live_execution') is True and approval.get('one_controlled_fault') is True,'explicit fault approval required')
            require(isinstance(approval.get('authority_reference'),str)and bool(approval['authority_reference'].strip()),'authority reference required')
            require(profile['execution_enabled'] is False and profile['deletion_enabled'] is False and profile['external_notifications_enabled'] is False,'disabled profile required')
            start=approval.get('not_before_unix');end=approval.get('not_after_unix');require(type(start)in [int,float]and type(end)in [int,float]and 0<end-start<=1200 and start<=time.time()<end,'approved window required');self.deadline_wall=end
            before=self.port.inventory();require(healthy(before),'initial health');require(all(not j['active'] for j in before['jobs'].values()),'active Job')
            require(before['brokers']['kaas-dev-dual-role-1']['uid']==approval['target_pod_uid'],'approved Pod UID differs')
            self.event('READINESS',snapshot=self.port.save('inventory-before',before))
            p=dict(profile['plan']);offsets=self.port.metadata(p,'before')
            p['baselines']={t:offsets['kaas-sbx-'+t+'-events']['committed']for t in ['a','b']};check_plan(p)
            for t in ['a','b']:
                f=offsets['kaas-sbx-'+t+'-events'];require(uint(f['members'])==0 and uint(f['log_end'])==p['baselines'][t] and uint(f['log_start'])<=p['baselines'][t],'initial lag or expiry')
            self.port.save('plan',p);self.event('PLAN_FROZEN',sha256=plan_hash(p));self.bound()
            seed=self.port.worker(p,'seed');audit=audit_phase(seed,'seed',p);self.event('SEED_EXPORTED_AND_AUDITED',audit=audit)
            # The audit reads the workspace-exported journal bytes and their native seals.
            current=self.port.inventory();same_identity(before,current);require(healthy(current),'fault admission health');self.bound()
            binding=self.port.bind_process();require(binding['pod_uid']==approval['target_pod_uid'],'process binding UID')
            require(self.clock()-binding['captured_monotonic']<=15,'stale process binding')
            require(self.clock()-self.started<=300,'seed age margin')
            self.port.save('fault-binding',binding);self.bound()
            # Durable intent is written BEFORE signal. An uncertain outcome never retries.
            self.t0=self.clock();t0_wall=time.time();self.fault_attempts=1;self.event('FAULT_INTENT_NO_RETRY',binding=binding,authority=approval['authority_reference'])
            receipt=self.port.signal(binding);self.event('FAULT_RECEIPT',receipt=receipt)
            while True:
                self.bound();now=self.port.inventory();same_identity(before,now,True)
                target=now['brokers']['kaas-dev-dual-role-1'];old=before['brokers']['kaas-dev-dual-role-1']
                if healthy(now)and target['restarts']==old['restarts']+1 and target['container_id']!=old['container_id']:
                    recovered_id=target['container_id'];break
                self.sleep(5)
            self.event('RECOVERED_HEALTH');post=self.port.worker(p,'recover');post_audit=audit_phase(post,'recover',p);self.event('POST_EXPORTED_AND_AUDITED',audit=post_audit);self.bound()
            final=self.port.metadata(p,'after')
            for t in ['a','b']:
                f=final['kaas-sbx-'+t+'-events'];base=p['baselines'][t]
                require(uint(f['members'])==0 and uint(f['committed'])==uint(f['log_end'])==base+17 and uint(f['log_start'])<=base,'final offset or retention gap')
            self.event('RECONCILED',records=34,original_value_bytes=34816);stable=self.clock()
            while self.clock()-stable<60:
                self.bound();now=self.port.inventory();same_identity(before,now,True);require(healthy(now),'stability health failed');require(now['brokers']['kaas-dev-dual-role-1']['container_id']==recovered_id and now['brokers']['kaas-dev-dual-role-1']['restarts']==before['brokers']['kaas-dev-dual-role-1']['restarts']+1,'recovered instance changed');self.sleep(5)
            self.bound();require(self.clock()-self.t0<=10800,'SRS recovery target exceeded')
            t1=self.clock();self.event('RECOVERY_STABLE',t0_monotonic=self.t0,t1_monotonic=t1)
            result={'status':'PASS_RST01_CONTROLLED_FOLLOWER_ONLY'if receipt.get('outcome')=='ACCEPTED'else'INCONCLUSIVE_FAULT_RECEIPT','records_reconciled':34,'original_value_bytes':34816,'missing_or_corrupt':0,'t0_monotonic':self.t0,'t1_monotonic':t1,'t0_wall_unix_seconds':t0_wall,'t1_wall_unix_seconds':time.time(),'recovery_seconds':t1-self.t0,'stable_seconds':self.clock()-stable,'fault_attempts':1,'full_R3_07_qualified':False,'inherited_storage_qualified':False,'runtime_acceptance':'SCOPED_LIVE_RESULT'if receipt.get('outcome')=='ACCEPTED'else'RECONCILED_FAULT_ATTRIBUTION_INCONCLUSIVE'}
        except Exception as error:
            result={'status':'INCOMPLETE_NO_AUTOMATIC_RETRY','fault_attempts':self.fault_attempts,'reason':str(error)if isinstance(error,(ValueError,AssertionError))else type(error).__name__,'runtime_acceptance':'NOT_PASSED'}
        finally:
            try:self.port.hold_terminal();result['new_jobs_held']=True
            except Exception:result['new_jobs_held']=False;result['status']='INCOMPLETE_CONTAINMENT_REVIEW_REQUIRED'
            result.update(deletion_enabled=False,external_notifications_enabled=False,next_run_armed=False)
            self.port.save('result',result)
        return result
