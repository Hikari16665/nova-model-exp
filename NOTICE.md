# NovaPRED-2 授权与来源

## 模型

NovaPRED-2L、NovaPRED-2U、NovaPRED-2.1L 和 NovaPRED-2.2M 的 GGUF 权重均按 GNU 通用公共许可证第 3 版（GPL-3.0-only）发布。单独下载的 GGUF 与随推理包分发的同名文件适用同一许可。

原模型由 Nova 发布，见 [Nova-1](https://github.com/nova-ime/nova-model/releases/tag/nova-1) 和[上游许可](https://github.com/nova-ime/nova-model/blob/main/LICENSE)。Hikari16665 于 2026 年 12 月 31 日完成以下修改。

| 发布版本 | 来源与修改 |
| --- | --- |
| NovaPRED-2L、NovaPRED-2.1L | 基于 Nova-1 Large，针对输入法联想进行后训练并合并权重 |
| NovaPRED-2U | 基于 Nova-1 Ultra，针对输入法联想进行后训练并合并权重 |
| NovaPRED-2.2M | 从 NovaPRED-2.1L 选层并蒸馏，共享输入和输出词嵌入，量化为 Q8_0 |

模型按现状提供，不附带任何担保。再分发时请保留来源、修改说明及 [GPLv3 全文](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/GPL-3.0-only.txt)。

## 推理

Hikari16665 编写的推理代码、规则、接口定义及描述实现结构与思路的文档按 [MIT 许可](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/MIT.txt) 发布。可以参考这些思路独立实现。复制或分发本实现及其实质部分时，请保留版权和许可声明。

[llama.cpp](https://github.com/ggml-org/llama.cpp) 和 Python 需另行安装，各自遵循原许可。
