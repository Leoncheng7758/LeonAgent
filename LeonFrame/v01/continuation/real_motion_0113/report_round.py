from pathlib import Path as P
import json,time,datetime,collections,csv
def j(s):return json.loads(P(s).read_text())
def txt(s):return (P('git_v01/reports')/s).read_text()
def save(s,x):(P('reports')/s).write_text(x)
def js(s,x):save(s,json.dumps(x,ensure_ascii=False,indent=2)+'\n')
P('reports').mkdir(exist_ok=True)
stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')
x=j('out/source_isolation.json'); v=j('out/acquire.json')
orig=j('screen_review.json'); a=j('real_verified.json'); f=j('film_real/reviewed.json'); m=j('film_admitted/new_manifest.json')
new=m['rows'][25:]; n=len(new)
rstat=collections.Counter(r['status'] for o in orig for r in o['rows'])
fstat=collections.Counter(r['decision'] for r in f['rows'])
fwhy=collections.Counter(k for r in f['rows'] for k in r['reasons'])
sources=len({r['source_sha256'] for r in a})
kdsrc=len({r['source_sha256'] for r in new})
candidates=sum(rstat.values())
screen=float(P('out/screen.log').read_text().split('screen_wall_s ')[-1].strip())
elapsed=j('out/production_timing.json')['wall_s']
step=56+n
modes=['film_kd','supervision']
runs={mode:j(f'out/{mode}_new/result.json') for mode in modes} if n else {}
metric=j('out/matched_eval_new.json')['mean'] if n else j('prior/out/matched_eval_new.json')['mean']
scene=j('out/regression_by_scene.json')
active={k:sum(r['seconds'] for r in v0['runs']) for k,v0 in runs.items()}
assert all(r['absolute_step']==step and r['actual_new_steps']==n and r['reload_identical'] for r in runs.values())
s={
 'jst':stamp,'acquisition':v,'filtered_source_count':x['fresh'],'excluded_source_count':len(x['removed']),
 'screened_candidates':candidates,'candidate_disposition':dict(rstat),'screen_cpu_s':screen,'observed_end_to_end_sample_admission_s':elapsed,
 'accepted_supervised_groups_new':len(a),'accepted_supervised_groups_total':83+len(a),'new_independent_video_sources':sources,'independent_video_sources_total':36+sources,
 'official_cpu_film_calls':f['calls'],'official_cpu_film_average_s':f.get('mean_inference_s'),'official_cpu_film_qc_cache_s':f.get('mean_validation_cache_s'),'film_decisions':dict(fstat),'film_rejections_overlapping':dict(fwhy),
 'new_true_kd_groups':n,'new_true_kd_sources':kdsrc,'total_true_kd_groups':25+n,'cpu_paired_updates_each':n,'active_optimizer_s':active,'recorded_absolute_step':step,
 'checkpoint':runs,'fixed_regression':metric,'fixed_regression_by_scene':scene,'gpu_steps':0,'added_fees':0,'commercial_release_approved':False
}
notes=f"""# LeonVideo internal interpolation (LeonFrame 57M) | {stamp}
- {v['verified']} source files verified. {x['fresh']} genuine originals proceeded through final training-data screening. Two known originals excluded before download; otherwise license metadata alone did not prevent one gameplay source from requiring visual quarantine. {candidates} real candidate windows: {dict(rstat)}. {len(a)} newly admitted supervision groups from {sources} independent originals, cumulative {83+len(a)} / {36+sources}. Screen {screen:.2f}s; end-to-end batch {elapsed:.1f}s including acquisition and manual review.
- Official FILM v1 on CPU: {f['calls']} predictions ({f.get('mean_inference_s')}s average). {dict(fstat)}; overlapping failures {dict(fwhy)}. +{n} actual teacher groups from {kdsrc} originals, cumulative {25+n}/100. Original span 0.20 s; only failed windows were tried at 0.10 s. No double counting or lowered gates, no held-out samples in training.
"""
if n:notes+=f"- Paired Step 56 restarts ran {n} independent real CPU optimizer updates each, at Step {step}. Both restored with identical output; the new checkout is verified locally, and Library persistence was not confirmed; active optimizer time {active}. Same 15-window regression: KD {metric['film_kd'][0]:.5f} dB / {metric['film_kd'][1]:.5f}; supervision {metric['supervision'][0]:.5f} dB / {metric['supervision'][1]:.5f}; prior KD {metric['prior_kd'][0]:.5f} dB; Farneback {metric['farneback'][0]:.5f} dB. Fixed regression is not final product acceptance.\n"
else:notes+="- No new admitted teacher update; paired checkpoint remains Step 56. Previous scores are retained, not a new test.\n"
if scene['new_eval']:
 worst=min(scene['observed_per_source'].items(),key=lambda v:v[1]['delta_db'])
 notes+=f"- Biggest fixed-set per-source change: {worst[0]} {worst[1]['delta_db']:+.4f} dB (3 windows); not an unseen final-holdout generalization claim.\n"
notes+="- The user's Step 36 SDK is unchanged. GPU 0 steps, zero additional fees. December 18 remains a target, not commercial release approval. Text-to-image work is separate.\n"
save('latest.md',notes+'\n## Previous verified record\n'+txt('latest.md'))
key='real_motion_0113_actual'
q=json.loads(txt('progress.json'));q.update(jst=stamp,phase='Real-source paired FILM continuation');q[key]=s;js('progress.json',q)
q=json.loads(txt('dataset_stats.json'));q[key]={k:u for k,u in s.items() if k not in ('checkpoint','fixed_regression','fixed_regression_by_scene')}
q[key]['source_files']=[{k:u[k] for k in ('id','source','author','license','original_sha1','original_sha256')} for u in x['sources']]
q[key]['real_supervision_admitted']=[{k:u[k] for k in ('id','source_url','source_sha256','files','license')} for u in a]
q[key]['film_admitted']=[{'id':u['id'],'source_sha256':u['source_sha256'],'license':u['license'],'teacher_sha256':u['teacher_audit']['prediction_sha256']} for u in new]
js('dataset_stats.json',q)
q=json.loads(txt('checkpoints.json'))
for k,r in runs.items():q.append(dict(profile='real_film_0113_'+k,private_archive=False,storage_status='local_verified_library_unconfirmed',step=step,weights_file=r['weights'],optimizer_rng_cursor_file=r['resume'],sha256=r['sha256'],parent_weights_sha256=r['parent_weights_sha256'],reloaded_identical=True))
js('checkpoints.json',q)
with P('reports/training_metrics.csv').open('w',newline='') as h:
 h.write(txt('training_metrics.csv').rstrip()+'\n');w=csv.writer(h)
 for k,r in runs.items():
  for row in r['runs']:w.writerow(['real_film_0113_'+k,'CPU',row['absolute_step'],row['true_frame_l1'],row['teacher_l1'] if row['teacher_l1'] is not None else '',row['teacher_output_used'],row['parameter_grad_norm'],'',''])
  w.writerow(['real_film_0113_regression_'+k,'CPU',step,'','',k=='film_kd','',*metric[k]])
save('teacher_license.md',f'# 实拍片源增量许可记录 | {stamp}\n- 新增片源许可、作者和SHA见 dataset_stats.json；FILM黑盒内研范围不变，正式发行IP审查依然开放。\n\n'+txt('teacher_license.md'))
save('blockers.md',f'# 当前阻塞 | {stamp}\n- 教师实拍合格 {25+n}/100。仍需扩充片源、正式测试与发行权利复核；未获得可用免费GPU。\n\n'+txt('blockers.md'))
print(notes)
