# 教师许可核查 | 2026-12-09

项目采用四层准入：代码、指定权重、实际训练源、衍生学生商用。以下不是法律结论；这一轮均未进入商业训练。

| 指定教师工件 | 代码 | 权重 | 训练源与衍生商用 |
|---|---|---|---|
| Practical-RIFE 4.25-lite | [MIT](https://github.com/hzwer/Practical-RIFE/blob/main/LICENSE) | [作者对所列下载明确 MIT](https://github.com/hzwer/Practical-RIFE#trained-model)，具体二进制须固定哈希。 | 此版本完整训练素材及其许可未核实；不得把论文版本训练清单视为 4.25-lite 的授予。暂不放行。 |
| GMFlow gmflow_things-e9887eda.pth | [Apache-2.0 与附加归属](https://github.com/haofeixu/gmflow/blob/main/LICENSE) | [作者公开工件](https://github.com/haofeixu/gmflow#evaluation)，未证实该文件单独的权利声明。 | [官方训练路径](https://github.com/haofeixu/gmflow#training)涉及 FlyingChairs、FlyingThings3D；[Freiburg Chairs](https://lmb.informatik.uni-freiburg.de/resources/datasets/FlyingChairs.en.html)及 [SceneFlow](https://lmb.informatik.uni-freiburg.de/resources/datasets/SceneFlowDatasets.en.html)为研究用途，不能由代码许可替代。隔离。 |
| RAFT raft-things.pth | [BSD-3-Clause](https://github.com/princeton-vl/RAFT/blob/master/LICENSE) | [官方预训练包](https://github.com/princeton-vl/RAFT#demos)已定位；工件独立许可证仍需确认。 | [官方训练路线](https://github.com/princeton-vl/RAFT#required-data)含 FlyingChairs/FlyingThings3D、其他路线含 Sintel/KITTI；具体权重链路与学生商用许可未齐。 |
| FILM Style SavedModel | [Apache-2.0](https://github.com/google-research/frame-interpolation/blob/main/LICENSE) | [官方预训练发布](https://github.com/google-research/frame-interpolation#pre-trained-models)已定位，具体包条款/哈希待核。 | [官方确认主要训练数据系 Vimeo-90K](https://github.com/google-research/frame-interpolation#datasets)，[数据原始发布页](https://data.csail.mit.edu/tofu/)未证实商用授权链。 |
| Wan2.2 TI2V-5B | [Apache-2.0](https://github.com/Wan-Video/Wan2.2/blob/main/LICENSE.txt) | [官方权重明确 Apache-2.0](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B)，拟使用版本未锁。 | 未获逐项训练素材与衍生商业使用链路证明；不作为本阶段低成本插帧教师。 |

实跑教师使用自研几何数据训练的神经融合器，配合 OpenCV DIS 和前后向投影；不包含第三方模型权重。视频文件的 CC0/CC BY 许可与片中人物、车牌和品牌等第三方权利分别复查。
