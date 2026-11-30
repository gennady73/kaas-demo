# Read existing synthetic fixture Secret in memory; no credentials saved.
sec=kg('/api/v1/namespaces/keycloak/secrets/kaas-c5-realm-bootstrap')['data']
tokens['admin'],receipt=authenticate('c5-admin',base64.b64decode(sec['c5-admin-password']).decode());record['admin_control_authentication']=receipt
record['deletion_properties']=[]
for name in ['apicurio.rest.deletion.group.enabled','apicurio.rest.deletion.artifact.enabled','apicurio.rest.deletion.artifact-version.enabled']:
 s,b,_=call('admin','GET','/admin/config/properties/'+name)
 if s!=200:raise RuntimeError('config_read_status_'+str(s))
 prop=json.loads(b)
 record['deletion_properties'].append({k:v for k,v in prop.items() if k in ['name','value','type','defaultValue','description','label']})
print('Deletion configuration:',json.dumps(record['deletion_properties']),flush=True)
# Inspect the required-action form without retaining HTML, cookies, or hidden values.
class ProfileForm(HTMLParser):
 def __init__(self):super().__init__();self.forms=[];self.current=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='form':self.current={'action':a.get('action'),'id':a.get('id'),'fields':[]};self.forms.append(self.current)
  if tag=='input' and self.current is not None:self.current['fields'].append(a)
 def handle_endtag(self,tag):
  if tag=='form':self.current=None
# Reuse the established PKCE flow, adding only a required-action inspection hook.
source_text=source.read_text();auth_source=source_text[source_text.index('def authenticate('):source_text.index('try:\n identity=')]
auth_source=auth_source.replace("raise RuntimeError('required_action_'+action)","inspect_profile(op,h.get('Location'),action)\n  raise RuntimeError('required_action_'+action)")
def inspect_profile(op,location,action):
 s,b,_=req(op,'GET',location)
 if s!=200:raise RuntimeError('profile_page_status_'+str(s))
 parser=ProfileForm();parser.feed(b.decode())
 record['profile_required_action']=action
 record['profile_forms']=[{'id':f['id'],'action_path':urlparse(f['action'] or '').path,'fields':[{'name':a.get('name'),'type':a.get('type'),'required':'required' in a,'has_value':bool(a.get('value'))} for a in f['fields']]} for f in parser.forms]
 print('Profile form projection:',json.dumps(record['profile_forms']),flush=True)
exec(compile(auth_source,'pkce-inspection','exec'))
try:authenticate('c5-denied',base64.b64decode(sec['c5-denied-password']).decode())
except RuntimeError as e:
 if str(e)!='required_action_VERIFY_PROFILE':raise
record['inspection_complete']=True
