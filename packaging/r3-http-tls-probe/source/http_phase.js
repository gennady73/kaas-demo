// Candidate only. One credential-free read-only GET through the actual k6/http stack.
import http from 'k6/http';
import exec from 'k6/execution';
const good='kaas-r2-evidence.kaas-demo.svc',bad='kaas-r3-sink-name-mismatch.invalid';
const phase=__ENV.R3_HTTP_PHASE,kind=__ENV.R3_HTTP_CASE,ip=__ENV.R3_HTTP_BACKEND;
const octets=(ip||'').split('.');
const validIP=octets.length===4&&octets.every(n=>/^(0|[1-9][0-9]{0,2})$/.test(n)&&Number(n)<256)&&
 (octets[0]==='10'||(octets[0]==='172'&&Number(octets[1])>=16&&Number(octets[1])<=31)||(octets[0]==='192'&&octets[1]==='168'));
if(!validIP||!['HCA','HHOST'].includes(kind)||!['positive_before','negative','positive_after'].includes(phase))throw new Error('probe_input');
export const options={insecureSkipTLSVerify:false,maxRedirects:0,noConnectionReuse:true,noVUConnectionReuse:true,
 discardResponseBodies:true,hosts:{[good]:ip,[bad]:ip},
 scenarios:{one:{executor:'shared-iterations',vus:1,iterations:1,maxDuration:'10s',gracefulStop:'0s'}}};
export default function(){
 const host=kind==='HHOST'&&phase==='negative'?bad:good;
 let result={schema:'kaas-r3-http-tls-phase/v1',phase,case:kind,outcome:'INCONCLUSIVE',http_client_invocations:1,
             status:0,error_code:0,peer_ip:'',tls_version:'',Kafka_requests:0,credential_headers:0};
 try{
  const r=http.get('https://'+host+':8443/__kaas_r3_tls_probe__',{
   redirects:0,timeout:'5s',responseType:'none',headers:{'User-Agent':'kaas-r3-tls-read-only'},tags:{name:'r3-http-tls-probe'}});
  result.status=r.status;result.error_code=r.error_code||0;result.peer_ip=r.remote_ip||'';result.tls_version=r.tls_version||'';
  // k6 v1.7.1 typed x509 mappings. Never match or emit r.error/message/body/headers.
  if(r.status===404&&result.error_code===1404&&result.tls_version&&result.peer_ip===ip)result.outcome='HTTP_TLS_OK';
  else if(r.status===0&&result.error_code===1310)result.outcome='X509_UNKNOWN_AUTHORITY';
  else if(r.status===0&&result.error_code===1311)result.outcome='X509_HOSTNAME_MISMATCH';
 }catch(_){/* An exception with no typed response is inconclusive. */}
 console.log(JSON.stringify(result));
 if(!['HTTP_TLS_OK','X509_UNKNOWN_AUTHORITY','X509_HOSTNAME_MISMATCH'].includes(result.outcome))exec.test.abort('r3_http_phase_inconclusive');
}
