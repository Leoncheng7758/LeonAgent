import collections,json,statistics
from pathlib import Path as P
a=json.loads(P('film_real/run.json').read_text())
d=collections.defaultdict(list)
for r in a['rows']:
 span=(r['frames_time'][-1]-r['frames_time'][0])/20
 d[f'{span:.2f}'].append(r)
out={}
for k,items in sorted(d.items()):
 out[k]={metric:statistics.mean(x[metric] for x in items if x[metric] is not None) for metric in ('psnr','ssim','roi')}
 out[k].update(calls=len(items),numeric_pass=sum(x['decision']=='await_visual' for x in items))
orig={x['id']:x for x in d['0.20']}
paired=[]
for r in d.get('0.10',[]):
 old=orig[r['parent_window_id']]
 paired.append({'id':old['id'],'psnr_delta_db':r['psnr']-old['psnr'],'ssim_delta':r['ssim']-old['ssim'],'motion_roi_delta_db':r['roi']-old['roi']})
res={'sampling_by_span':out,'paired_failed_fullspan_shortspan_comparisons':paired,'pair_mean_psnr_delta_db':statistics.mean(r['psnr_delta_db'] for r in paired) if paired else None,'does_not_override_acceptance_thresholds':True}
P('out/span_diagnostic.json').write_text(json.dumps(res,indent=2));print(res)
