try:
 age_expr='time() - timestamp('+expr+')';print('Ageexpression',age_expr,flush=True)
 age_samples=query('recorded-series-age-followup',age_expr);print('Sampleages',[(s['metric'].get('__name__'),s['value'][1])for s in age_samples],flush=True)
except urllib.error.HTTPError as err:
 raw=err.read(8192)
 try:detail=json.loads(raw)
 except Exception:detail={}
 message=detail.get('error','');safe=message[:1500]if isinstance(message,str)and not any(s in message.lower()for s in ['bearer','password','token='])else'REDACTED'
 save('age-query-diagnostic',{'HTTP_status':err.code,'error_type':detail.get('errorType'),'message':safe,'expression':age_expr,'read_only':True});print('Agequeryerror',err.code,safe,flush=True)
