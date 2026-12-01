# Retry only a normal read following an interrupted GET; no rule resync or test.
try:
 sample=query('recorded-series-followup',expr)
 print('Currentrecordedvalues',[(s['metric'].get('__name__'),s['value'][1])for s in sample],flush=True)
except urllib.error.HTTPError as err:
 body=err.read(8192)
 try:detail=json.loads(body);errtype=detail.get('errorType');message=detail.get('error','')
 except Exception:errtype='NON_JSON';message=''
 # Query errors contain metric expressions/addresses, never request headers. Keep no raw response.
 safe_message=message[:900]if isinstance(message,str)and not any(x in message.lower()for x in ['bearer','password','token='])else'REDACTED'
 save('interrupted-query-diagnostic',{'HTTP_status':err.code,'error_type':errtype,'message':safe_message,'read_only':True,'new_mutations_or_sync_requests':0})
 print('NormalqueryHTTPerror',err.code,errtype,safe_message,flush=True)
