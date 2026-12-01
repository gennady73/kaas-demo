# One unauthenticated normal UI/discovery GET per selected public endpoint, no probes or data API.
import urllib.request,urllib.error,ssl
assert json.loads((O/'inventory-closeout.json').read_text())['status']=='READ_ONLY_LAUNCH_INVENTORY_COMPLETE'
public=json.loads((O/'public-ingress-CA.json').read_text())
ctx=ssl.create_default_context(cafile=str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt'));ctx.load_verify_locations(cadata=public['data']['ca-bundle.crt'])
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx),NoRedirect())
suffix='.apps.ocp.rddgh.sandbox3088.opentlc.com'
selected=[('Registry_UI','https://kaas-c5-registry-ui'+suffix+'/'),('Keycloak_issuer_discovery','https://sso'+suffix+'/realms/kaas-c5-poc/.well-known/openid-configuration'),('ArgoCD_UI','https://openshift-gitops-server-openshift-gitops'+suffix+'/')]
observed=[]
for label,url in selected:
 req=urllib.request.Request(url,method='GET',headers={'Accept':'application/json'if label=='Keycloak_issuer_discovery'else'text/html'})
 try:
  with opener.open(req,timeout=10)as resp:status=resp.status;ctype=resp.headers.get('Content-Type');body=resp.read(131073);location=resp.headers.get('Location')
 except urllib.error.HTTPError as e:status=e.code;ctype=e.headers.get('Content-Type');body=e.read(131073);location=e.headers.get('Location')
 assert len(body)<=131072
 x={'component':label,'URL':url,'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'HTTP_status':status,'content_type':ctype,'CA_and_hostname_verified':True,'authenticated':False,'redirect_followed':False,'body_saved':False,'cookies_or_headers_saved':False}
 if label=='Keycloak_issuer_discovery':
  d=json.loads(body);expected='https://sso'+suffix+'/realms/kaas-c5-poc';assert status==200 and d['issuer']==expected;x.update(issuer=d['issuer'],authorization_endpoint=d['authorization_endpoint'],token_endpoint=d['token_endpoint'],jwks_uri=d['jwks_uri']);assert all(d[k].startswith(expected+'/')for k in ['authorization_endpoint','token_endpoint','jwks_uri'])
 else:assert status in [200,301,302,303,307,308],'public_UI_unavailable'
 observed.append(x);save('public-UI-discovery-readiness',observed)
print('Public RegistryUI, Keycloak issuer and ArgoUI reachable via verified TLS; no login/token/schema/data operation',flush=True)
