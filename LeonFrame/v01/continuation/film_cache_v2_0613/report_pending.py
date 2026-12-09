"""Publish candidate metadata only; do not change historical admitted or training counts."""
import argparse,collections,datetime,hashlib,json,time
from pathlib import Path as P
from PIL import Image
import cv2,numpy as np
from screen import ph
p=argparse.ArgumentParser();p.add_argument('--round',required=True);p.add_argument('--pending-before',required=True,type=int);z=p.parse_args()
R=P('reports');R.mkdir(exist_ok=True)
def read(f):return json.loads(P(f).read_text())
def old(f):return (P('git_v01/reports')/f).read_text()
def save(f,s):(R/f).write_text(s)
def js(f,o):save(f,json.dumps(o,ensure_ascii=False,indent=2)+'\n')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def fingerprint(path,frames):
 out={}
 for n,h in frames.items():
  p=P(path)/n;assert sha(p)==h
  out[n]=np.packbits(ph(np.asarray(Image.open(p).convert('RGB')))).tobytes().hex()
 return out
acq=read('out/acquire.json');iso=read('out/source_isolation.json');sup=read('real_verified.json');screen=read('screen_review.json');du=read('out/cross_round_audit.json')
teacher=read('film_real/run.json') if P('film_real/run.json').is_file() else dict(rows=[],calls=0)
visual=read('review.json');review=read('teacher_review.json');assert set(review)=={r['id'] for r in teacher['rows'] if r['decision']=='await_visual'}
rawcount=collections.Counter(r['status'] for o in screen for r in o['rows'])
why=collections.Counter(k for r in teacher['rows'] for k in r['reasons'])
passed=sum(bool(r['pass']) for r in review.values())
t=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')
rawtime=float(P('out/screen.log').read_text().split('screen_wall_s ')[-1])
total_wall=time.time()-float(P('out/launch_epoch').read_text())
in_m=teacher.get('mean_inference_s')
data={'jst':t,'acquisition':acq,'screened_candidate_count':sum(rawcount.values()),'screen_disposition':dict(rawcount),'screen_wall_seconds':rawtime,'recomputed_same_original_with_privacy_crop':False,'redo_counted_as_additional_source_or_candidate':False,'acquisition_to_review_elapsed_s':total_wall,'new_supervised_pending':len(sup),'new_supervised_sources_pending':len({r['source_sha256'] for r in sup}),'teacher_cpu_calls':teacher['calls'],'teacher_cpu_mean_s':in_m,'teacher_qc_mean_s':teacher.get('mean_validation_cache_s'),'teacher_numeric_pass':len(review),'teacher_visual_pass_pending':passed,'teacher_overlapping_rejection_reasons':dict(why),'pending_cumulative_records':z.pending_before+passed,'historical_trained_true_KD':33,'historical_supervised_groups':103,'historical_independent_sources':42,'historical_latest_step':64,'new_formal_teacher_admission':0,'new_GPU_student_steps':0,'new_CPU_student_steps':0,'new_loss':None,'new_regression':None,'historical_checkpoint_readable':False,'additional_fees':0,'cross_batch_dedup_audit':du,'teacher_temporal_span_diagnostic':read('out/span_diagnostic.json') if P('out/span_diagnostic.json').is_file() else None}
preview=[]
for r in teacher['rows']:
 row={k:r[k] for k in ('id','source_sha256','prediction_sha256','frames_time','files','psnr','ssim','roi','reasons','decision','inference_s')}
 row.update(teacher_cache_key=r['key'],span_s=(r['frames_time'][-1]-r['frames_time'][0])/20,visual_review=review.get(r['id']))
 if review.get(r['id'],{}).get('pass'):
  assert sha(P('film_real/cache')/(r['key']+'.png'))==r['prediction_sha256']
  row['dct63bits']=fingerprint(r['input_dir'],r['files'])
 preview.append(row)
key=f'real_motion_{z.round}_inventory_pending'
dataset=json.loads(old('dataset_stats.json'))
dataset[key]={**data,'source_manifest':[{k:x.get(k) for k in ('id','source','author','license','original_sha1','original_sha256','isolation_reason','changes')} for x in iso['sources']+iso['removed']],'supervision_candidates':[{**{k:r[k] for k in ('id','source_sha256','files','frames_time')},'dct63bits':fingerprint(r['input_dir'],r['files'])} for r in sup],'teacher_candidates':preview,'source_visual_disposition':[{'id':x['id'],'advanced_to_teacher_candidate':any(r['id'].split('/')[0]==x['id'] for r in sup),'screen_reject_reason':visual['reject'].get(x['id'])} for x in screen]}
profile=read('out/film_cache_version.json') if P('out/film_cache_version.json').is_file() else None
data.update(reproduction_schema=profile,teacher_calls_by_source=dict(collections.Counter(r['id'].split('/')[0] for r in teacher['rows'])),private_checkpoint_new=None,throughput_formal=None)
dataset[key].update(data)
js('dataset_stats.json',dataset)
progress=json.loads(old('progress.json'));progress.update(jst=t,phase='Audited data candidates; student checkpoint inaccessible');progress[key]=data;js('progress.json',progress)
g='未测' if in_m is None else f'{in_m:.3f} 秒/次'
brief=f'''# LeonVideo 57M 插帧｜{t}
- 学生 Step 64 仍无法访问。本轮 CPU/GPU 训练 0 步，无新 Loss、验证分数或检查点；历史有 33 组教师样本实际入训；另已验收 103 组监督样本，来自 42 个独立片源，并非全部入训。新增费用 0；12 月 18 日仍是研发目标，不是商用验收。
- 预查 {len(acq['intended'])} 个标题，{acq['verified']} 份原件完成文件级许可和哈希核对。筛选 {sum(rawcount.values())} 窗，{dict(rawcount)}，有 {len(sup)} 组本轮监督候选；自动筛查 {rawtime:.2f} 秒，全程 {total_wall:.1f} 秒。
- FILM CPU 实跑 {teacher['calls']} 次，平均 {g}；{len(review)} 次数值通过，{passed} 组也通过本批目视。失败可重叠：{dict(why)}。记录待历史完整去重累计 {z.pending_before+passed}，正式入训无新增。
- 能读取的跨批三帧指纹 {du['historical_unique_triplet_fingerprints']} 个，均识别对应的重复重放；这不是对完整历史训练集的替代。
'''
save('latest.md',brief+'\n## Previous verified record\n'+old('latest.md'))
save('blockers.md',f'# 检查点复查 | {t}\n- 已知完整私有档案仍待可读；未将旧步骤或本轮候选计为新训练。\n\n'+old('blockers.md'))
save('teacher_license.md',f'# 本轮实拍授权 | {t}\n- 所有候选仅在文件级 CC0 和来源隔离下做研发复核，无商用许可升级。\n\n'+old('teacher_license.md'))
for f in ('training_metrics.csv','checkpoints.json'):save(f,old(f))
P('out/round_result.json').write_text(json.dumps(data,indent=2));print(brief)
