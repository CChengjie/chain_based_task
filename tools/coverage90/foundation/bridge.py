# Existing SYS test bodies are executed through the fixed helper. Keep partial
# registry claims partial and omit deferred locators; no standalone PASS is copied.
bridgecases=[]
SKIP={'SYS-OPS-DELIVERY-NOTES-FORMAT','SYS-OPS-DELIVERY-NOTES-SEED-ACCOUNTS','SYS-OPS-DELIVERY-NOTES-PROVISIONS','SYS-OPS-CLEAN-DRAFTS','SYS-OPS-SEED-ACCOUNTS','SYS-OPS-FUTURE-CONFIG-INDEPENDENCE','SYS-OPS-DELIVERY-NOTES','SYS-OPS-FUTURE-CONFIG'}
EV=ROOT/'specification-first/episodes/C311-REF-SYS/evaluation'
for name in ['cases.json','identity-cases.json','service-cases.json','external-cases.json','ops-cases.json']:
 for original in json.loads((EV/'config'/name).read_text())['cases']:
  if original['id'] in SKIP:continue
  locs=[l for l,claim in original['provisions'].items() if claim!='deferred']
  if not locs:continue
  id='cov90-sys-bridge-'+original['id'].lower().removeprefix('sys-')
  a=assertion(id+'.outcome',locs,'.status=="pass"')
  a['rule']='Runs actual '+original['id']+' test body: '+original['expect']
  a['scope_claims']={l:original['provisions'][l] for l in locs}
  c={'id':id,'stage':'inherited-sys-adapter','applies_to':['candidate','B','ref'],'steps':[{'op':'python_case','case_id':original['id'],'assertions':[a]}],'expect':original['expect'],'supplement':'docs/evaluation-supplements/FND-SYS-EVAL-002.md','requires_fixture':name=='external-cases.json','inherited_scope_claims':a['scope_claims']}
  bridgecases.append(c)
(OUT/'bridge-cases.json').write_text(json.dumps({'schema':'c311-evaluation-cases-v5','cases':bridgecases},indent=2)+'\n')
print('bridge',len(bridgecases))

# FND status-label provenance is checked by actual catalogue equality in the
# existing SYS STATUS-LABEL-CATALOGUE body, not merely label-field presence.
for c in bridgecases:
 if c['steps'][0]['case_id']=='SYS-STATUS-LABEL-CATALOGUE':
  c['steps'][0]['assertions'][0]['workorder_refs']+=refs(F,['12.13'])
  bind(F,['12.13'],[c['steps'][0]['assertions'][0]['id']])
(OUT/'bridge-cases.json').write_text(json.dumps({'schema':'c311-evaluation-cases-v5','cases':bridgecases},indent=2)+'\n')
