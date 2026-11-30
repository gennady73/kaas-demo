def complete_profile(op,location,action):
 if action!='VERIFY_PROFILE':raise RuntimeError('unexpected_required_action')
 u=urlparse(location)
 if u.scheme!='https' or u.netloc!=urlparse(SSO).netloc or u.path!='/realms/kaas-c5-poc/login-actions/required-action':raise RuntimeError('unsafe_profile_location')
 s,b,_=req(op,'GET',location)
 if s!=200:raise RuntimeError('profile_page_read_failed')
 parser=ProfileForm();parser.feed(b.decode());forms=[f for f in parser.forms if f['id']=='kc-update-profile-form']
 if len(forms)!=1:raise RuntimeError('unexpected_profile_form')
 form=forms[0];u=urlparse(form['action'] or '')
 if u.scheme!='https' or u.netloc!=urlparse(SSO).netloc or u.path!='/realms/kaas-c5-poc/login-actions/required-action':raise RuntimeError('unsafe_profile_action')
 fields={a['name']:a.get('value','') for a in form['fields'] if a.get('name')}
 if set(fields)!={'email','firstName','lastName'} or any(fields.values()):raise RuntimeError('profile_not_expected_empty_fixture')
 fields.update({'email':'c5-denied@example.invalid','firstName':'C5','lastName':'Denied'})
 s,b,h=req(op,'POST',form['action'],urlencode(fields).encode(),{'Content-Type':'application/x-www-form-urlencoded'})
 record['profile_resolution']={'account':'c5-denied','action':'VERIFY_PROFILE','method':'self-service authorization-code PKCE required-action form','set_fields':fields,'post_status':s,'role_or_password_or_realm_configuration_changed':False}
 return s,b,h
source_text=source.read_text();auth_source=source_text[source_text.index('def authenticate('):source_text.index('try:\n identity=')]
auth_source=auth_source.replace("raise RuntimeError('required_action_'+action)","s,b,h=complete_profile(op,h.get('Location'),action)\n  loc=urlparse(h.get('Location',''));q=parse_qs(loc.query)")
exec(compile(auth_source,'pkce-profile-completion','exec'))
tokens['denied'],receipt=authenticate('c5-denied',base64.b64decode(sec['c5-denied-password']).decode())
if receipt['registry_roles']:raise RuntimeError('no_role_fixture_has_registry_roles')
record['denied_authentication']=receipt;sec=None
path='/groups/c0-r3-06-20261130-090210-0550-admin/artifacts/schema';group=path.split('/artifacts/')[0]
record['positive_controls']=[]
def control(label,path):
 data=case(label,'admin','GET',path,[200]);record['positive_controls'].append({'case':label,'body_sha256':hashlib.sha256(data).hexdigest()});return data
metadata=control('admin_same_artifact_exists',path)
content=control('admin_same_content_readable',path+'/versions/1/content')
versions=control('admin_versions_before',path+'/versions')
rules=control('admin_rules_before',path+'/rules')
case('absent_candidate_before','admin','GET',group+'/artifacts/denied-must-not-exist',[404])
checks=[('denied_metadata_read','GET',path,None),('denied_content_read','GET',path+'/versions/1/content',None),('denied_create_artifact','POST',group+'/artifacts',{'artifactId':'denied-must-not-exist','artifactType':'AVRO','firstVersion':ver('1',schema1)}),('denied_update_metadata','PUT',path,{'description':'must not change'}),('denied_create_version','POST',path+'/versions',ver('denied-must-not-exist',schema2)),('denied_delete_artifact','DELETE',path,None),('denied_create_rule','POST',path+'/rules',{'ruleType':'VALIDITY','config':'FULL'}),('denied_admin_configuration','GET','/admin/config/properties/apicurio.rest.deletion.artifact.enabled',None)]
for label,method,payloadPath,payload in checks:case(label,'denied',method,payloadPath,[403],payload)
for label,p,original in [('metadata_unchanged',path,metadata),('content_unchanged',path+'/versions/1/content',content),('versions_unchanged',path+'/versions',versions),('rules_unchanged',path+'/rules',rules)]:
 current=case(label,'admin','GET',p,[200])
 if json.loads(current)!=json.loads(original):raise RuntimeError('resource_changed_'+label)
case('rejected_artifact_still_absent','admin','GET',group+'/artifacts/denied-must-not-exist',[404])
record['jobs_after']=jobs();record['jobs_unchanged']=record['jobs_before']==record['jobs_after']
if not record['jobs_unchanged']:raise RuntimeError('protected_jobs_changed')
record['profile_requirement_resolved']=True
record['no_role_permissions']='PASS_EIGHT_DENIALS_403_WITH_ADMIN_POSITIVE_CONTROLS'
record['deletion_root_cause']='Three effective deletion feature flags false; v3 implementation explicitly throws NotAllowedException405. Not a route or missing-admin-role failure.'
record['deletion_configuration_changed']=False
record['retained_registry_fixtures']='UNCHANGED_TWO_GROUPS_TWO_ARTIFACTS_THREE_VERSIONS'
record['outcome']='NO_ROLE_PASS_DELETION_CAUSE_CONFIRMED_POLICY_UNCHANGED'
print(record['outcome'],flush=True)
