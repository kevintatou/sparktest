#!/usr/bin/env python3
import json, os, pathlib, re, subprocess, time
root=pathlib.Path(__file__).resolve().parent
fdev=pathlib.Path(os.environ.get('FDEV',str(root/'bin/fdev'))).resolve()
results=pathlib.Path(os.environ.get('FREENET_LAB_RESULTS',str(root/'results'))).resolve()
rows=[]
for peers,gateways in [(20,2),(50,4),(100,8)]:
 for threshold in (0,1):
  name=f'diagnostic-{peers}-gate-{threshold}'
  path=results/name
  path.mkdir(parents=True,exist_ok=True)
  args=[str(fdev),'test','--name',f'diagnostic-{peers}','--seed','0xDEADBEEF','--gateways',str(gateways),'--nodes',str(peers-gateways),'--events','100','--ring-max-htl','12','--max-connections','20','--min-connections','6','--latency-min','10','--latency-max','50','--min-success-rate',str(threshold),'--print-summary','--print-network-stats','--disable-metrics','single-process']
  env=dict(os.environ,RUST_LOG='error,freenet::node::testing_impl=info,fdev=info')
  t=time.monotonic()
  with (path/'run.log').open('w') as f:
   p=subprocess.Popen(['timeout','--kill-after=5s','90s',*args],stdout=f,stderr=subprocess.STDOUT,env=env)
   _,status,ru=os.wait4(p.pid,0); p.returncode=os.waitstatus_to_exitcode(status)
  wall=round(time.monotonic()-t,3)
  raw=(path/'run.log').read_text(errors='replace')
  row=dict(peers=peers,gateways=gateways,event_flag=100,threshold=threshold,seed='0xDEADBEEF',exit=p.returncode,wall_s=wall,peak_rss_kib=ru.ru_maxrss,subscribe_errors=raw.count('Cannot subscribe to contract'),nat_errors=raw.count('Failed NAT traversal'),datagrams=[int(x) for x in re.findall(r'datagrams_seen: (\d+)',raw)],convergence=[int(x) for x in re.findall(r'Convergence achieved during propagation, converged: (\d+)',raw)],reported_completed='Direct simulation completed successfully' in raw,command=args)
  (path/'result.json').write_text(json.dumps(row,indent=2)+'\n'); rows.append(row)
  (results/'diagnostic-matrix.json').write_text(json.dumps(rows,indent=2)+'\n')
  print(json.dumps({k:v for k,v in row.items() if k!='command'}),flush=True)
