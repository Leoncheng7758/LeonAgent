# LeonVideo 57M 插帧｜2026-12-10T07:45:00+09:00
- 合并 27 组既有待审记录，来自 13 个原片。25 组有 75 个原始帧的精确摘要和感知指纹，300 对候选之间未发现达到既定重复阈值的记录；另有 2 组缺历史帧哈希，仍隔离。可验证的历史教师预测摘要 28 个，未发现与待审预测相同；这不是完整历史去重，也未恢复图像。
- Step 64 续训档仍不可读。无新下载、教师推理、正式入训、Loss 或检查点；CPU/GPU 学生各新增 0 步。57M 之后只用 CPU。历史实训教师数据 33 组，已验收监督 103 组（非全部已训练），本轮费用为 0。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T07:17:38+09:00
- 学生 Step 64 仍无法访问。本轮 CPU/GPU 训练 0 步，无新 Loss、验证分数或检查点；历史有 33 组教师样本实际入训；另已验收 103 组监督样本，来自 42 个独立片源，并非全部入训。新增费用 0；12 月 18 日仍是研发目标，不是商用验收。
- 预查 14 个标题，4 份原件完成文件级许可和哈希核对。筛选 113 窗，{'low_motion': 52, 'admitted': 10, 'visual_rejected': 31, 'near_duplicate': 17, 'blur': 1, 'cut_or_excess_motion': 2}，有 10 组本轮监督候选；自动筛查 8.78 秒，全程 163.3 秒。
- FILM CPU 实跑 11 次，平均 2.123 秒/次；8 次数值通过，5 组也通过本批目视。失败可重叠：{'motion_roi_psnr_below_21': 3}。记录待历史完整去重累计 27，正式入训无新增。
- 能读取的跨批三帧指纹 55 个，均识别对应的重复重放；这不是对完整历史训练集的替代。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T06:45:31+09:00
- 学生 Step 64 仍无法访问。本轮 CPU/GPU 训练 0 步，无新 Loss、验证分数或检查点；历史有 33 组教师样本实际入训；另已验收 103 组监督样本，来自 42 个独立片源，并非全部入训。新增费用 0；12 月 18 日仍是研发目标，不是商用验收。
- 预查 14 个标题，3 份原件完成文件级许可和哈希核对。筛选 56 窗，{'visual_rejected': 26, 'admitted': 9, 'near_duplicate': 1, 'low_motion': 20}，有 9 组本轮监督候选；自动筛查 9.91 秒，全程 116.5 秒。
- FILM CPU 实跑 13 次，平均 1.864 秒/次；5 次数值通过，3 组也通过本批目视。失败可重叠：{'ssim_below_0.90': 8, 'psnr_below_28': 3, 'motion_roi_psnr_below_21': 2}。记录待历史完整去重累计 22，正式入训无新增。
- 能读取的跨批三帧指纹 46 个，均识别对应的重复重放；这不是对完整历史训练集的替代。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T06:16:50+09:00
- 学生 Step 64 仍无法访问。本轮 CPU/GPU 训练 0 步，无新 Loss、验证分数或检查点；历史有 33 组教师样本实际入训；另已验收 103 组监督样本，来自 42 个独立片源，并非全部入训。新增费用 0；12 月 18 日仍是研发目标，不是商用验收。
- 预查 7 个标题，3 份原件完成文件级许可和哈希核对。筛选 88 窗，{'admitted': 11, 'low_motion': 26, 'visual_rejected': 28, 'near_duplicate': 22, 'cut_or_excess_motion': 1}，有 11 组本轮监督候选；自动筛查 12.69 秒，全程 140.6 秒。
- FILM CPU 实跑 16 次，平均 1.823 秒/次；6 次数值通过，4 组也通过本批目视。失败可重叠：{'psnr_below_28': 9, 'motion_roi_psnr_below_21': 8, 'ssim_below_0.90': 3}。记录待历史完整去重累计 19，正式入训无新增。
- 能读取的跨批三帧指纹 34 个，均识别对应的重复重放；这不是对完整历史训练集的替代。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T05:48:00+09:00
- 用同一组已核哈希的实拍帧，对 FILM v1 实测 CPU 推理 6 次，平均 4.028 秒（冷启动单次实推，不代表流水线吞吐）。3/3 种配置各自在两个独立进程得到字节相同的 PNG；打开和关闭 oneDNN 时仅 5 个像素的某一通道相差 1/255，但文件哈希不同。历史原缓存仍未复原，4/6 次与上一轮复跑一致。新实验缓存键区分模型、输入、软件与 CPU 配置，不覆盖旧文件。
- 无新增片源或正式样本，待审仍 15 组；学生 Step 64 检查点仍不可访问，本轮 CPU/GPU 各 0 步，无新 Loss、Checkpoint 或独立评测。历史实训教师组 33，监督已验收 103 组（42 个原片），新增费用 0。12 月 18 日仍是目标。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T05:18:15+09:00
- 整理 15 组待审记录（8 个已知独立原片）。13 组三帧共 39 个 PNG 的 SHA-256 和感知指纹与原记录一致；早期 2 组原 PNG 哈希缺失，只按推定帧序重建待核。
- 官方 FILM v1 权重压缩包已核哈希。CPU 原样复跑 15 次，平均 1.446 秒，15 组均过原数值门槛，PSNR 最大差 0.000023 dB。15 个新预测与原预测 PNG 哈希均不同，只记录差异，不覆盖历史缓存。
- 无新原片、无新准入、无学生新 CPU/GPU 步及新 Loss/测试/Checkpoint。Step 64 仍不可见。确认历史已有 33 组蒸馏入训，另累计 103 组监督验收（42 个原片），并非全部训练。未新增费用；12 月 18 日仍是交付目标，未确认商用发行。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T04:46:14+09:00
- 学生 Step 64 仍无法访问。本轮 CPU/GPU 训练 0 步，无新 Loss、验证分数或检查点；历史有 33 组教师样本实际入训；另已验收 103 组监督样本，来自 42 个独立片源，并非全部入训。新增费用 0；12 月 18 日仍是研发目标，不是商用验收。
- 预查 9 个标题，8 份原件完成文件级许可和哈希核对。筛选 233 窗，{'visual_rejected': 112, 'low_motion': 70, 'near_duplicate': 42, 'cut_or_excess_motion': 4, 'admitted': 4, 'blur': 1}，有 4 组本轮监督候选；自动筛查 15.12 秒，全程 170.5 秒。
- FILM CPU 实跑 5 次，平均 2.474 秒/次；3 次数值通过，3 组也通过本批目视。失败可重叠：{'ssim_below_0.90': 2}。记录待历史完整去重累计 15，正式入训无新增。
- 能读取的跨批三帧指纹 30 个，均识别对应的重复重放；这不是对完整历史训练集的替代。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T04:17:25+09:00
- 学生 Step 64 仍无法访问。本轮 CPU/GPU 训练 0 步，无新 Loss、验证分数或检查点；历史已有 33 组教师样本实际入训；另累计验收 103 组监督样本，来自 42 个独立片源，并非全部已训练。新增费用 0；12 月 18 日仍是研发目标，不是商用验收。
- 预查 7 个标题，3 份原件完成文件级许可和哈希核对。筛选 102 窗，{'low_motion': 64, 'admitted': 6, 'visual_rejected': 20, 'near_duplicate': 12}，有 6 组本轮监督候选；自动筛查 20.90 秒，全程 136.9 秒。
- FILM CPU 实跑 6 次，平均 2.900 秒/次；6 次数值通过，3 组也通过本批目视。失败可重叠：{}。记录待历史完整去重累计 12，正式入训无新增。
- 能读取的跨批三帧指纹 24 个，均识别对应的重复重放；这不是对完整历史训练集的替代。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T03:47:16+09:00
- 学生 Step 64 仍无法访问。本轮 CPU/GPU 训练 0 步，无新 Loss、验证分数或检查点；历史已有 33 组教师样本实际入训；另累计验收 103 组监督样本，来自 42 个独立片源，并非全部已训练。新增费用 0；12 月 18 日仍是研发目标，不是商用验收。
- 预查 7 个标题，2 份原件完成文件级许可和哈希核对。筛选 53 窗，{'visual_rejected': 27, 'cut_or_excess_motion': 17, 'admitted': 5, 'near_duplicate': 4}，有 5 组本轮监督候选；自动筛查与重裁 19.49 秒，不将重裁窗口重复入账，全程 177.2 秒。
- FILM CPU 实跑 10 次，平均 2.795 秒/次；1 次数值通过，1 组也通过本批目视。失败可重叠：{'psnr_below_28': 9, 'motion_roi_psnr_below_21': 4, 'ssim_below_0.90': 8}。记录待历史完整去重累计 9，正式入训无新增。
- 能读取的跨批三帧指纹 18 个，均识别对应的重复重放；这不是对完整历史训练集的替代。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T03:17:17+09:00
- Step 64 私有检查点仍未在本轮工作环境出现；未重试已被拒绝的文件库访问。新增学生 CPU/GPU 0 步，无新 Loss 或评分，历史累计 33 组实拍蒸馏、103 监督组和 42 独立片源。费用 0，仍无正式发行验收。
- 本轮查 12 标题，5 原片通过文件级许可和字节校验，筛 124 个窗口，{'admitted': 7, 'near_duplicate': 27, 'visual_rejected': 67, 'cut_or_excess_motion': 15, 'low_motion': 8}。7 监督候选／3 独立片源，筛查 18.70 秒；到候选审核实际 175.1 秒。
- FILM CPU 13 次，平均 2.761 秒/次；1 次过数值门槛，1 组通过本批目视，仍待历史完整去重，未入训。重叠失败：{'psnr_below_28': 10, 'ssim_below_0.90': 12, 'motion_roi_psnr_below_21': 4}。
- 重用上轮 11 个可复核指纹，重复正控 11 个均检出；仅覆盖可读待审指纹，不能替代缺失的全部历史训练样本。再次留存候选元数据，不公开帧、缓存或私有权重。

## Previous verified record
# LeonVideo 57M 插帧｜2026-12-10T02:49:34+09:00
- 最近学生实测 Step 64 在本轮训练环境仍不可见；Library 读取范围未恢复。未重跑未经验证的旧权重，无新增 CPU/GPU 学生步、Loss 或验证结果。历史累计 33 组真蒸馏，103 组监督窗口/42 个独立片源；本轮均不重复计数。
- 片源预查 7 标题，5 份原片完成许可及字节核验。筛查 143 个窗口（{'visual_rejected': 76, 'near_duplicate': 17, 'admitted': 9, 'cut_or_excess_motion': 10, 'low_motion': 31}），其中 9 组本批监督候选，来自 2 个独立片源，未计正式入训。自动筛 54.57 秒，端到端到候选审查 250.8 秒。
- 官方 FILM v1 实跑 CPU 13 次，均 3.1165 秒/次。数值过线 8，目视合格待跨批去重 5；失败原因可重叠：{'psnr_below_28': 5, 'motion_roi_psnr_below_21': 4}。首次把本批候选帧索引、精确哈希及只读感知指纹留在报告，用于后续复核；不公开图片、缓存或权重。新增费用 0。商用验收未通过，12 月 18 日维持为目标。

## Previous verified record
# LeonVideo 57M 插帧研发｜2026-12-10T02:18:33+09:00
- 云工作环境已连接，但此前 Step 64 的私有检查点不在本轮环境，Library 档案恢复返回 403（当前范围不包含目标文件）。Step 64 是历史最后实测，不是当前可恢复版本；之前库内确认的最近版本是 Step 56，含完整训练清单的配对档案是 Step 52。本次没有回退或启动未经核验的续训。
- 官方 FILM v1 权重与原有 SHA256 相符，CPU 推理恢复。7 标题核验、4 份原片通过文件许可和校验，游戏素材在推理前隔离。筛选 69 窗，{'visual_rejected': 45, 'near_duplicate': 14, 'admitted': 6, 'cut_or_excess_motion': 4}，得到 6 组通过本批视频和文件级核验的监督候选，待历史感知去重。
- 真实 FILM CPU 推理 10 次，均值 2.0502 秒；2 数值过线，2 也通过本批目视，在补齐历史感知去重和检查点前隔离，未计正式入训。拒绝原因可重叠：{'psnr_below_28': 8, 'ssim_below_0.90': 5, 'motion_roi_psnr_below_21': 5}。从片源请求到候选审查 170.5 秒。本轮无新增正式合格组、CPU/GPU 学生 optimizer 步数均为 0、无新 Loss 或评分、新增费用 0。
- 历史 Step 64 的固定 15 窗结果仍是 24.98 dB（纯监督 25.00、传统光流 28.53），不是本轮新测试。12 月 18 日维持为目标，续训恢复时间未确认。Step 36 SDK 不变。

## Previous verified record
# LeonVideo internal interpolation (LeonFrame 57M) | 2026-12-10T01:50:02+09:00
- 5 source files verified. 4 genuine originals proceeded through final training-data screening. Source preflight used the media-level CC0 allowlist and source hash isolation; manual exclusions are included in the source audit. 91 real candidate windows: {'visual_rejected': 69, 'near_duplicate': 6, 'admitted': 12, 'cut_or_excess_motion': 4}. 12 newly admitted supervision groups from 3 independent originals, cumulative 103 / 42. Screen 9.29s; end-to-end batch 220.4s including acquisition and manual review.
- Official FILM v1 on CPU: 19 predictions (0.7504811278947607s average). {'admit': 6, 'auto_reject': 12, 'visual_reject': 1}; overlapping failures {'psnr_below_28': 7, 'ssim_below_0.90': 7, 'motion_roi_psnr_below_21': 11}. +6 actual teacher groups from 3 originals, cumulative 33/100. Original span 0.20 s; only failed windows were tried at 0.10 s. No double counting or lowered gates, no held-out samples in training.
- Paired Step 58 restarts ran 6 independent real CPU optimizer updates each, at Step 64. Both restored with identical output; the new checkpoint is verified locally, and Library persistence was not confirmed; active optimizer time {'film_kd': 27.33514230700348, 'supervision': 26.54575216700505}. Same 15-window regression: KD 24.97910 dB / 0.66033; supervision 25.00487 dB / 0.66028; prior KD 24.77158 dB; Farneback 28.52732 dB. Fixed regression is not final product acceptance.
- Biggest fixed-set per-source change: insect -0.0013 dB (3 windows); not an unseen final-holdout generalization claim.
- The user's Step 36 SDK is unchanged. GPU 0 steps, zero additional fees. December 18 remains a target, not commercial release approval. Text-to-image work is separate.

## Previous verified record
# LeonVideo internal interpolation (LeonFrame 57M) | 2026-12-10T01:19:38+09:00
- 6 source files verified. 5 genuine originals proceeded through final training-data screening. Two known originals excluded before download; otherwise license metadata alone did not prevent one gameplay source from requiring visual quarantine. 182 real candidate windows: {'visual_rejected': 95, 'near_duplicate': 42, 'cut_or_excess_motion': 35, 'admitted': 8, 'low_motion': 2}. 8 newly admitted supervision groups from 3 independent originals, cumulative 91 / 39. Screen 10.20s; end-to-end batch 262.3s including acquisition and manual review.
- Official FILM v1 on CPU: 14 predictions (0.7891992265001265s average). {'admit': 2, 'auto_reject': 12}; overlapping failures {'motion_roi_psnr_below_21': 12, 'psnr_below_28': 10, 'ssim_below_0.90': 7}. +2 actual teacher groups from 2 originals, cumulative 27/100. Original span 0.20 s; only failed windows were tried at 0.10 s. No double counting or lowered gates, no held-out samples in training.
- Paired Step 56 restarts ran 2 independent real CPU optimizer updates each, at Step 58. Both restored with identical output; the new checkout is verified locally, and Library persistence was not confirmed; active optimizer time {'film_kd': 9.164914652999869, 'supervision': 9.646242783000162}. Same 15-window regression: KD 24.77158 dB / 0.65916; supervision 24.79831 dB / 0.65930; prior KD 24.64763 dB; Farneback 28.52732 dB. Fixed regression is not final product acceptance.
- Biggest fixed-set per-source change: sands -0.0036 dB (3 windows); not an unseen final-holdout generalization claim.
- The user's Step 36 SDK is unchanged. GPU 0 steps, zero additional fees. December 18 remains a target, not commercial release approval. Text-to-image work is separate.

## Previous verified record
# LeonVideo internal interpolation (LeonFrame 57M) | 2026-12-10T00:51:50+09:00
- 4 source files verified, 4 proceeded to local screening. 122 real candidate windows: {'low_motion': 46, 'visual_rejected': 27, 'near_duplicate': 45, 'admitted': 4}. 4 newly admitted supervision groups from 2 independent originals, cumulative 83 / 36. Screen 6.09s; end-to-end batch 144.2s including acquisition and manual review.
- Official FILM v1 on CPU: 4 predictions (0.9285350574998574s average). {'admit': 4}; overlapping failures {}. +4 actual teacher groups from 2 originals, cumulative 25/100. No lowered gates or held-out samples in training.
- Paired Step 52 restarts ran 4 independent real CPU optimizer updates each, at Step 56. Both restored with identical output; active optimizer time {'film_kd': 18.512381103000735, 'supervision': 19.43795039000088}. Same 15-window regression: KD 24.64763 dB / 0.65863; supervision 24.65568 dB / 0.65865; prior KD 24.71950 dB; Farneback 28.52732 dB. Fixed regression is not final product acceptance.
- The user's Step 36 SDK is unchanged. GPU 0 steps, zero additional fees. December 18 remains a target, not commercial release approval. Text-to-image work is separate.

## Previous verified record
# LeonFrame V0.1 | 2026-12-10T00:24:23+09:00
- Commons checked 13 file titles, verified 11 eligible originals before isolation; 4 new source originals went through training-data screening. 7 were excluded or reserved prior to training. Acquisition and provenance exclusions: [{'source': 'braid', 'error': 'AssertionError', 'reason': 'size over bounded batch budget'}, {'source': 'stilt', 'error': 'AssertionError', 'reason': 'size over bounded batch budget'}].
- 152 real candidate windows, automatic screening 14.47s, disposition {'visual_rejected': 58, 'near_duplicate': 39, 'low_motion': 36, 'admitted': 8, 'cut_or_excess_motion': 11}. 8 true-frame supervised candidates admitted from 2 source originals; project total 79 / 34. Verified no replay of the frozen sources. Observed wall-clock from first request through new training-sample acceptance: 551.4s; it includes the two bounded batches, quarantine and manual decisions.
- Actual official FILM CPU predictions 16 from 2 sources, average 0.983s; QA/cache 0.036s, excluding human review. Accepted new targets average 31.364 dB against their own ground-truth frame; this is not cross-scene generalization. Decisions {'auto_reject': 10, 'admit': 5, 'visual_reject': 1}, real teacher admissions +5 from 1 originals, total 21/100; the quality threshold is unchanged. All 8 original 0.20s-span windows failed; resampling at 0.10s gave 6 numeric passes and 5 final passes. All 5 derive from one source, limiting coverage. 
- Same samples/order/budget from the two Step 47 checkpoints: 5 real CPU KD updates (25.13s active) and 5 matched CPU supervision updates (24.12s), both at Step 52; checkpoint reloaded. Same 15 windows: KD 24.71950 dB / 0.65875, matched 24.67787 dB / 0.65858, prior KD 24.61580 dB / 0.65700, Farneback 28.52732 dB / 0.75242. Not a product signoff.
- Separate supervision-only detour from paired supervision Step 47: three previously unused verified real groups, 14.27s active, saved and reloaded at Step 50. Fixed 15-window PSNR 24.58942 dB; not a matched comparison and not added to the KD branch.
- One newly verified file is reserved as a final-holdout candidate (not trained and no model scores); third-party visual review and final protocol still open: sturgeon / source SHA-256 25edb02ab9028e15139a408ddf61022d7a0e0fdd855211feaa625939b3416423.
- One early FILM diagnostic on an already-known original is separately excluded by SHA256 and fails the motion ROI gate; CPU 1.798s. This is not a new source, sample, or training update.
- On the same 15 regression windows and frozen Step 47, 16px tile overlap changed PSNR from 24.61580 to 24.62004 dB; average CPU inference 1.42s to 2.29s. The overlap mode was not adopted. Direct 256px input is incompatible with this checkpoint architecture (requires 64px tiles).
- SDK remains fixed at private Step 36. GPU 0 updates/seconds, zero additional fees; rights check before release and December 18 target unchanged.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T23:57:05+09:00
- Commons batch checked eight file titles and verified six file-level CC0 originals. One existing bird original was excluded by source SHA-256 and one ferris-wheel clip was excluded as gameplay containing third-party assets. Four new real sources passed source gating (distant tram, cat in wheel, bicycle-snow parallax, mill mechanism); no new HTTP 429.
- 116 real candidate windows, automatic screening 10.55s, disposition {'admitted': 15, 'near_duplicate': 20, 'visual_rejected': 66, 'low_motion': 4, 'cut_or_excess_motion': 11}. 15 true-frame supervised candidates admitted from 4 source originals; project total 71 / 32. Verified no replay of the frozen sources.
- Actual official FILM CPU predictions 16 from 4 sources, average 0.672s; QA/cache 0.032s, excluding human review. Decisions {'admit': 6, 'auto_reject': 9, 'visual_rejected': 1}, real teacher admissions +6 from 4 originals, total 16/100; the quality threshold is unchanged. 
- Same samples/order/budget from the two Step 41 checkpoints: 6 real CPU KD updates (27.01s active) and 6 matched CPU supervision updates (27.89s), both at Step 47; checkpoint reloaded. Same 15 windows: KD 24.61580 dB / 0.65700, matched 24.56494 dB / 0.65658, prior KD 24.48431 dB / 0.65119, Farneback 28.52732 dB / 0.75242. Not a product signoff.
- SDK remains fixed at private Step 36. GPU 0 updates/seconds, zero additional fees; rights check before release and December 18 target unchanged.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T23:38:02+09:00
- While the fixed private Step 36 SDK was packaged and independently run, the research branch continued. Step 36 SDK was not overwritten. Original SDK weights and optimizer remain private; this repo stores only code, metrics, and hashes.
- Four new file-level CC0 original turbine sources passed SHA-1 verification and original-source separation. 87 candidate windows, disposition {'admitted': 12, 'visual_rejected': 57, 'near_duplicate': 18}. 12 new real supervised groups, project total 56/28 independent original videos.
- Official FILM CPU produced 12 real predictions on the 4 sources, mean 2.202s/call and 0.062s validation/cache (excludes manual inspection). 6 fail machine thresholds and 1 fails visual blade geometry; 5 distinct teacher admissions from 3 originals; cumulative real 10/100. Same thresholds unchanged; rotor-only source variety remains a limitation.
- Same data/order/optimizer budget added 5 true CPU updates to each real branch from their existing Step 36 checkpoints, now at **Step 41**; KD 77.33s and supervision 65.13s active, verified restart. Independent alternative branches are not totaled with the matched lines.
- Same 15 verified regression windows: real KD 24.48431 dB / 0.65119; matched real supervision 24.49545 dB / 0.65143; prior KD 24.69985 dB / 0.65728; prior supervision 24.63611 dB / 0.65653; Farneback 28.52732 dB / 0.75242. This limited recurring set is not final acceptance.
- GPU steps 0, zero new charges; the final IP review and product-quality gate remain open; December 18 stays the target.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T23:19:57+09:00
- One bounded Commons source query, no new HTTP 429. Four file-level CC0 downloads verified by SHA1; three independent new source files (train-window parallax, static-view moving railcar, mechanical paddle wheel), one duplicate already in the corpus automatically quarantined by SHA-256. Two other source titles did not qualify on source quality/provenance.
- 131 nonoverlapping candidate windows inspected by the CPU gates (17.64s automated screen), dispositions {'low_motion': 25, 'visual_rejected': 44, 'admitted': 10, 'cut_or_excess_motion': 14, 'already_known_source': 38}. Newly admitted actual real supervision: 10 windows from 3 raw videos, project total 44 / 24. 
- Actual official FILM v1 CPU inferences 20 at 2.279s average; first 10 0.2s-span windows all failed. Retested 10 overlapping 0.1s-span alternatives (one group per family, quality thresholds unchanged); alternative decisions {'auto_reject': 10}; qualifying real teacher samples +0, cumulative 5/100, synthetic kept separate. No lowered threshold.
- No new real teacher update. Real KD Step 36 remains the latest true-only branch; no rejected teacher labels entered the student.
- Independent pure-supervision branch: 3 true CPU updates to Step 39, 35.89s active, verified reload. The previous matched control remains unchanged. Staged model comparison is not a KD result.
- Same 15 fixed windows: standalone supervision 24.80022 dB / 0.65839; parent matched supervision 24.63611 dB / 0.65653; parent real KD 24.69985 dB; Farneback 28.52732 dB. No final product acceptance.
- GPU 0 updates/seconds, no fees. FILM internal R&D permission unchanged, final commercial IP review open, December 18 target unchanged.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T22:49:39+09:00
- Real footage: of 13 candidate files, 12 requests returned Commons HTTP 429; 1 uploaded-author CC0 paddle-wheel video was acquired and SHA1 verified. A 0.4 s frame span produced 13 excess-motion/cut rejects; a different 0.2 s span at the same quality thresholds produced 11 auto rejects, 1 visually near-duplicate reject, and 1 qualified true-supervision window. No new real training steps. Real supervision inventory: 34 distinct windows / 21 sources; real FILM target inventory remains 5 windows / 4 sources.
- Actual pinned FILM v1 CPU inference on the one new real window failed (15.80 dB / 0.53691; motion ROI 13.57 dB). No real teacher admission and no progression toward 100 real groups this period. No failed sample was used in training.
- Supplemental original geometry: 12 distinct deterministic source scenes rendered, 12 official-FILM CPU inferences (mean 2.136s; no downloads or third-party assets for these scenes). 7 automatic rejects, 3 visual rejects for doubled rotor edges or broken occlusion, 2 synthetic admissions. Synthetic counts are separate, not included in the real 5/100 goal.
- Matched CPU run resumed both Step 36 checkpoints using their real optimizer/RNG/cursor. The 2 new synthetic windows each ran once as a separate **Step 38 experimental branch**: 2 true FILM KD updates (12.99s), and 2 matched true-supervision updates (15.94s). Checkpoints both reloaded with identical outputs; no real-only Step 36 artifacts overwritten.
- Same 15 fixed real held-out windows: synthetic branch KD 24.61954 dB / 0.65719, matched 24.61065 dB / 0.65719; real-only parent KD 24.69985 dB / 0.65728; traditional Farneback 28.52732 dB / 0.75242. These are regression checks only, not final acceptance.
- GPU zero/unconfirmed, no additional fees. FILM internal development continues under owner authorization; final commercial release IP review remains open. December 18 target unchanged.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T22:33:06+09:00
- Owner authorized FILM black-box outputs for commercial-oriented internal R&D at 22:26 JST. This supersedes prior internal teacher gating. The student retains its own 57,434,816-parameter architecture and does not load FILM weights; no commercial release authorization is claimed.
- Google Kaggle FILM TensorFlow2 v1, version ID 1049, archive SHA-256 `f1d044762913d2dba32a927c12b8b03384c04efe9bc9dd4cf6cbc13f98c3ded2`. CPU actually ran 33 predictions from 20 authorized original videos, mean 1.874s per prediction; validation/cache 0.066s per prediction. Batch 66.63s including model load, excluding manual QA and acquisition.
- Quality dispositions: 26 automatically refused; 7 machine-screen passes were manually inspected. Two refused because the foreground rod/steel ball was missing or ghosted. Four new plus one previously isolated/reverified lead to **5 distinct FILM admissions from 4 originals**. Existing supervised originals/groups remain 20/33 (no new source acquisition).
- Executed **5 genuine CPU optimizer steps with FILM-target gradients**, and 5 matched CPU supervision steps; both now Step 36 from the same Step 31 start (same true frames and budget). Total active time: KD 27.12s, matched supervision 30.87s. Separate checkpoint hashes and successful reloads recorded. Neither stage's steps are added onto the independent Step 39 lineage.
- Fixed paired 15-window regression set: KD 24.69985 dB / 0.65728; matched supervision 24.63611 dB / 0.65653; starting Step 31 24.55576 dB / 0.65588; traditional Farneback 28.52732 dB / 0.75242. Small repeated benchmark, not independent final acceptance or proof of generalized gains.
- Apache text, pinned artifact identity, official model page and model-card provenance retained. Upstream Vimeo-90K/third-party rights remain a commercial-release IP review item, not an internal training block. GPU updates/time 0, no new fees. December 18 goal unchanged; 100 qualified teacher groups not yet reached.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T22:17:23+09:00
- Controlled FP32 CPU branch from Step 31 to rigid-motion **Step 33**; retained the Step 39 outdoor branch separately. Exactly 2 genuine supervised AdamW steps, 14.53s active, 7.26s/update; peak 1958 MiB, 4 compute threads, 9 visible logical CPUs. No repetition to fill steps. No teacher targets.
- 10 source files checked; 7 failed file-level CC0 and/or own-work admission. Three CC0 originals passed SHA1, 87 candidate windows, {'visual_rejected': 20, 'near_duplicate': 45, 'admitted': 2, 'low_motion': 19, 'cut_or_excess_motion': 1}. Step 33 branch used 25 real groups overall; project-wide 33 deduplicated groups from 20 sources across both branches. Automatic screen 9.48s, excludes download and manual review; qualified end-to-end throughput not measured.
- Same 15 frozen windows from five sources: Step 31 24.5558 dB / 0.65588; Step 39 24.1271 dB / 0.64650; rigid Step 33 24.4982 dB / 0.65573; Farneback 28.5273 dB / 0.75242. Fast billiards subset (3 windows): 38.8266, 36.7359, 38.5323, 46.4413 dB respectively. No production acceptance. The frozen regression suite has guided round-to-round comparisons, so a separate untouched final evaluation is still needed.
- Both private checkpoint parts reloaded with identical output. Weight SHA-256 `be81a0cfc488b9a6aec7567ebe306a3c912056c2633776e4bf52ccb848ad7464`; optimizer/RNG/cursor SHA-256 `3fc8a8d1204afbe93ce834e3fe475cd3232e0bbfba337b1bba65bf29622cdfaf`.
- No new license clearance for FILM, no new teacher inferences/admissions/KD steps. No GPU or login confirmation; no duplicate allocation request. GPU 0 seconds and updates; GPU runtime specifications and speed not measured. Zero new cost; December 18 remains the delivery target, not a confirmed production-quality release.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T21:48:26+09:00
- Verified CPU FP32 continuation of 57,434,816-parameter student from Step 31 to **Step 39**. 8 actual supervised AdamW updates, 75.22s active, 9.40s/update, peak process RSS 1967 MiB, four compute threads. Newly accepted windows trained exactly once. No KD or GPU updates.
- Verified 5 independent CC0 videos, 125 cropped chronological triplets, 8 accepted from 5 sources. Counts: {'visual_rejected': 62, 'admitted': 8, 'low_motion': 6, 'cut_or_excess_motion': 12, 'near_duplicate': 37}. Automatic screen 38.67s (download and manual review excluded). Pool: 31 groups from 19 videos.
- Fixed paired evaluation (5 sources, 15 clips, 256px): Step 31 24.5558 dB / 0.65588; Step 39 24.1271 dB / 0.64650; Farneback 28.5273 dB / 0.75242. Not production acceptance.
- Private split checkpoint tested by reloading weight and optimizer and matching output. Weight SHA-256 `b60417920b3498b97582f105639e363beb7d0b17558db8d35735658ebce09d28`, optimizer/RNG/cursor `697beb283077ad1722949e9867bddecd5cab5d9688c0dd6e3a766b8e40f1525f`.
- No confirmed Colab or Kaggle login update, so no duplicate request. New FILM teacher infer, commercial admission, and formal distillation steps all zero. No fees. Deadline unchanged.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T21:16:57+09:00
- Free GPU: no sign-in confirmation since the last live Colab check; no repeat allocation attempt. Fresh quota unknown, GPU 0 seconds/updates and latency/speedup unmeasured. No new fee. Kaggle quota remains unverified.
- Nine new verified CC0 originals, 168 windows; five admitted from four originals, total 23 groups / 14 train sources. Automatic screening 22.94s (sum of both runs; excludes download and human assessment). Quality decisions: {'low_motion': 81, 'admitted': 5, 'near_duplicate': 49, 'visual_rejected': 33}. Airborne cloud footage was quarantined, though file-level CC0 passed, because the same author contributes to the frozen set.
- 57,434,816-parameter CPU Step 26 to Step 31, 5 verified new FP32 supervisory optimizer updates, once for each new group; 37.02 s active, 7.40 s/update, 4 compute threads, 1994 MiB peak RSS. KD 0, no new teacher runs.
- Paired 15 frozen windows / five sources: Step 26 24.4095 dB / 0.65247, Step 31 24.5558 dB / 0.65588, Farneback 28.5273 dB / 0.75242. Still below traditional optical flow and not ready for production.
- Verified reloaded split checkpoint; private weights SHA-256 `a7b035a03c957e92a696684336cf2e87af7235c86bd523e542febd4ceef0b4ea`, optimizer/RNG/cursor SHA-256 `4fdd1c1894d458939cbce0adb49c5ea8723098838163a14b1de87caa31488c1e`. Deadline Dec 18 unchanged.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T20:47:33+09:00
- Free Colab T4: one Connect T4 click opened **Google sign-in required**. This is an authentication blocker before allocation; a fresh quota denial cannot be inferred. No GPU identified, 0 GPU seconds/updates, GPU FILM time and acceleration unmeasured. Kaggle quota not verified; no paid resources used.
- Four independently recorded file-level CC0 originals verified, 108 windows; **6 admitted from 3 sources**, cumulative **18 groups / 10 sources**. Automatic screening 21.90s; human acceptance excluded from the throughput measurement. This period: {'visual_rejected': 63, 'cut_or_excess_motion': 18, 'admitted': 6, 'near_duplicate': 21}.
- 57,434,816-parameter FP32 CPU continuation from Step 20, **6 genuine supervised optimizer updates to Step 26** using the six previously unused groups once each. 42.26 s active compute, 7.04 s/update; peak process RSS 1973 MiB, 9 visible logical CPUs, four compute threads.
- Paired, 15 frozen windows from five sources: Step 20 24.2949 dB / 0.65144; Step 26 24.4095 dB / 0.65247; Farneback 28.5273 dB / 0.75242. This is not production acceptance.
- Private split checkpoint reload verified with identical inference output. Weight SHA-256: `a25109941680fa83c7cb18f195d59986c991ad7cbcacc7d271b205b0cb1e7004`; optimizer/RNG/cursor SHA-256: `b60db4159d5530333043ef3e2f8be0a055c6d8e31655e933d3dff581594281a5`.
- New teacher runs 0, formal KD groups 0, KD updates 0. FILM commercial teacher authorization status unchanged. No change to Dec 18 target or zero-charge constraint.

## Previous verified record
# LeonFrame V0.1 | 2026-12-09T20:31:43+09:00
- Verified **57,434,816 parameters**. Resumed both weights and AdamW optimizer at CPU step 8. **12 new real FP32 supervised optimizer steps, reached Step 20**; one pass over 12 admitted groups, including the four already queued and the three new groups. KD 0; GPU 0. Batch: two 64px tiles per microbatch, eight microbatches per 256px group, four CPU compute threads.
- Active optimizer-step time 108.37 s (9.03 s/update). 9 visible logical CPUs; current phase process peak RSS 2187 MiB. Loss range 0.019525–0.187009, different groups.
- Source production: four new CC0 originals verified against Commons SHA-1, 95 candidates, three accepted from two new originals; total 12 accepted groups, seven origins. 25 cuts/excess motion, 27 low motion, 10 perceptual duplicates, 30 visual rejections. No rights-sensitive downloads accepted into training. Decoder/screening only was measured; end-to-end rate not validated.
- Independent paired evaluation, 15 frozen windows / five sources, full 256px output: Step 8 **23.9538 dB / 0.64394**, Step 20 **24.2949 dB / 0.65144**, Farneback **28.5273 dB / 0.75242**. Not production acceptance.
- Reloaded checkpoint, equal output with reloaded model, optimizer restored, RNG and data cursor stored. Whole checkpoint SHA-256 `f283356bfc02aed7b696157875d4e4ef1b6fd1e9dceec8ee69fd1d065a90db92`; no weights committed.
- Isolated FILM CPU rerun: **12** calls, 3.462 s/call, 2 passed numerical/motion gates, 1 passed visual research review; commercial training credits: 0.
- Prior live free Colab check did not provide GPU; next reasonable recheck remains scheduled, no GPU seconds or acceleration measured. No new charges. Commercial KD currently separate and blocked at license risk gate; the supervised branch is active. Delivery target Dec 18 unchanged; no production quality claims.

## Previous verified record
# LeonFrame V0.1 · 半小时实测

记录：2026-12-09T19:17:54+09:00。教师评测集冻结，与训练分离。

- Google FILM TensorFlow2/film/1 精确发布工件标注 Apache 2.0，CPU 加载成功，已日志确认 30/100 真实推理，平均 1.874 秒/组；临时数值过线 10，运动/ROI筛查过线 9，尚无完整目视结论。不外推跨场景质量。
- 上一轮同批独立基准 RIFE 100组，PSNR 27.316dB、SSIM 0.7235、CPU 0.078s/组，综合过线18条，均留出。本期 RIFE/自研无新增推理，GMFlow/RAFT无新增推理。
- 新增文件级 CC0 原视频 1 个，通过实拍监督 3 组（本轮送审3组、拒绝0）；累计 5 组合格监督样本、3个训练源。57M 读上一轮权重及优化器继续 4 个实际 CPU 监督步（本轮编号5–8），实际 Loss 0.054612、0.140012、0.092488、0.054831，保存并重新加载通过。新增可商用第三方教师入训 0 组、0 蒸馏步、GPU 0 步。
- 固定15窗5源同条件：57M 续训前 23.062 dB / 0.5939，续训后 23.029 dB / 0.5947；传统光流 25.625 dB / 0.6666。
- 当前权重 SHA256 `23d234cc32ff4547a3134a0e5aaf1f70b41b941c6ca7769c711ae551f29a726b`。新增费用 0，端到端合格产能未测，12月18日目标不变但质量及产量无保证。

## FILM 五场景测试完成 · 2026-12-09T19:20:09+09:00
- 100 次 CPU 实推，五个原视频与上轮 RIFE 严格同窗；FILM 平均 28.450 dB、SSIM 0.7325，平均 1.794 s/次。RIFE 27.316 dB、SSIM 0.7235，平均 0.078 s/次。CPU 单次平均比值约 23 倍，分别在不同批次测，非同进程绝对延迟基准。
- FILM 数值两项过线 37/100；24/100 同时过运动区和时序筛查；目视核查 24，过 23（旋转 20，沙地镜头 3），1 个薄边局部模糊拒收。其余 76 在数值或运动区前置门淘汰，未做目视。数值失败 63（52 双失败、2 仅PSNR、9 仅SSIM）；另有 13 数值过但运动/ROI 不合格，其中运动面积、ROI各12项，存在重叠。桌球、虫体遮挡和水面 0 过。新教师入训仍为 0，留出只作固定评估。
- RIFE 做低成本初筛、FILM 做旋转/镜头专项复核是目前实测支持的研究分工；不可视为生产放行。FILM 流水线 189.2 s/100 窗含加载、推理、缓存和自动评分，不含人工与采集，不是合格产能。

## P0 免费 GPU 核查
- Colab：已登录原项目会话，实际点击 Connect GPU。页面响应 200 但拒绝分配，错误标题 `Cannot connect to GPU backend`，正文 `You cannot currently connect to a GPU due to usage limits in Colab.` 未切换 CPU、未购买计算单元、未重跑旧 Wan。历史同项目早期100M试验记录曾显示 Tesla T4 和 80 步，不属于本次 57M V0.1。
- Kaggle：已确认 Code 入口当前未登录，账户配额及加速器未验证、未启动。Google Cloud Billing：本会话访问返回 403/Site Unavailable；未验证实时赠金或 GPU 配额，未启动、升级、购买资源。
- 当前 GPU 型号/显存/CUDA、Torch 与 TensorFlow GPU 检测、FILM GPU 耗时及加速比均未测；GPU运行 0 秒，GPU优化器 0 步，新增合格商用蒸馏 0。CPU 同窗最终参照 1.793711 秒/组；早期30窗的1.87不是完整100窗基准。
- 独立 Notebook 支持免费T4手动确认、两框架实机检测、100固定窗推理、导入 CPU Step8 权重及优化器、AMP、动态批量/累积和真实步计数。完成静态编译、输入哈希隔离检查、无 GPU 的停止测试；不能代替 GPU 实测。私有文件不在本仓库。商用 KD 保持关闭。

### 19:35 JST：新 Notebook 的明确 T4 请求复核
点击 `Connect T4` 后界面一度显示已连接，但 `nvidia-smi` 返回 `FileNotFoundError: [Errno 2] No such file or directory: 'nvidia-smi'`；19:35:29 JST 实机检测：`/dev/nvidia*=[]`、`torch.cuda.is_available()=False`、设备名和显存为空、TensorFlow GPU 列表 `[]`。因此实际连接为无 GPU 后端，未执行 FILM 或学生训练，不计入 GPU 运行。仅断开本次新建的临时运行时。

## 19:43 JST 定时核对
- P0 免费 GPU：无新可用信号，未重复刷连接。最近 Colab 实测显示仅无 GPU 后端；Kaggle 登录交接等待回复，账户额度未验证；GCP 账单 403，按 Free Trial 限制未启动任何资源。型号/显存/CUDA、GPU FILM 延迟及加速比未测。GPU 0 秒、0 个真实训练步，新增正式蒸馏 0 组、0 步，零新增费用。
- 新获得 1 个文件级 CC0 原视频、机械钟连续运动。CPU 解码 422 帧，抽取21个不重叠候选，20个与保留样本感知近似不计，1个检查通过进入独立普通监督池。累计合格普通监督6组/4源，本期新样本尚未训练；旧 GPU Notebook 输入包仍固定5组。留出窗无变更。此单源处理不作为批量产能。
- 训练保持上一 57M CPU Step 8，无新增 CPU 步、Loss、Checkpoint、教师推理或验证结果。100 固定窗 CPU FILM 基线 1.794 秒/组，固定15窗学生23.03 dB 对传统25.62 dB。

## 20:13 JST 定时核对
- P0 免费 GPU 未有新可用信号，本轮未重试；Colab 最近实测没有 GPU，Kaggle 无登录确认，Google Cloud 未启动资源。GPU 时间0秒、真实步0、FILM GPU延迟/加速比/型号/显存/CUDA未测；GPU FILM 与新CPU教师推理皆0，费用0。
- 2个原视频均用文件级CC0和原文件SHA1核对，各解码600帧，74不重叠窗中64自动淘汰（低运动33、近重复31），10目视复核后只留独立翻转点阵3组。牛顿摆两组因操作手入镜/球越过画面边缘且模糊拒绝，其余5组因过于相似拒绝。累计9组/5个授权训练原视频。当前仍5组的原GPU输入包不变；新样本独立归档，未进行训练。单段自动处理秒数不含人工，不是批量合格产能。
- 上次检查点仍为57M CPU Step 8；无新增CPU/GPU训练、Loss或商用蒸馏。FILM同窗CPU均时1.794秒，学生15窗23.03 dB，传统25.62 dB。12月18日仍为交付目标，进度不足以保证完整质量/产量。
