# NovaPRED-2 系列

NovaPRED 用在输入法里。每次只预测下一个词元，选中一个候选后，再接着往下猜。

[下载模型和推理包](#下载与使用)

## 性能与表现

用同一套本机规则跑了 10,000 条回归题。比如原文接下来是“今天”，候选里有“今”或“今天”都算命中。

**候选命中率，5,000 个随机切点**

![在 5,000 个随机切点上，首选、前三和前五的命中率](assets/novapred-2/candidates.svg)

**前三命中率，按已输入字数分组**

![已输入 1 至 3 字、4 至 7 字、8 至 55 字时的前三命中率](assets/novapred-2/input.svg)

另外 5,000 条只看纯汉字前文。1 至 3 字共 3,000 条，4 至 7 字和 8 至 55 字各 1,000 条。

**标点未误报率和命中率**

![首选未误报标点的比例，以及标点在首选和前三的命中率](assets/novapred-2/marks.svg)

随机切点里有 4,623 处接汉字，首选没给标点就算未误报。另有 358 处接标点，和原文标点相同才算命中。

图中两组对照均在本机实测。规则表按最近 1 至 3 个词元查频次，采用 Witten–Bell 平滑。小型神经网络采用前馈结构，约 400 万参数，最多看前 6 个词元。两者都用 2.1L 的训练样本，前馈网络从头训练了两轮。

## 下载与使用

想直接试用，下载**含权重的推理包**就够了。已有 GGUF 的话，下载同一行的推理源码，解压后把权重放在 `predict.py` 旁边。

| 模型 | 纯权重 | 推理源码，不含权重 | 含权重的推理包 |
| --- | --- | --- | --- |
| NovaPRED-2L | [GGUF，446 MB](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2L.gguf) | [源码 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2L-inference.zip) | [推理包 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2L-bundle.zip) |
| NovaPRED-2U | [GGUF，1.21 GB](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2U.gguf) | [源码 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2U-inference.zip) | [推理包 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2U-bundle.zip) |
| NovaPRED-2.1L | [GGUF，446 MB](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2.1L.gguf) | [源码 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2.1L-inference.zip) | [推理包 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2.1L-bundle.zip) |
| NovaPRED-2.2M | [GGUF，202 MB](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2.2M-Q8_0.gguf) | [源码 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2.2M-inference.zip) | [推理包 ZIP](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2.2M-bundle.zip) |

需另装 Python 3.11 或更新版本，并把 [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) 的 `llama-server` 加入 PATH。解压后，在 `predict.py` 所在目录运行

```bash
python3 -B predict.py -k 5 "今天晚上一起去"
```

标点、用字和个人信息占位规则随推理源码提供。单独使用 GGUF 时，输入法需要自行处理这些规则。

模型权重采用 [GPLv3](LICENSES/GPL-3.0-only.txt)。推理代码、接口定义以及实现结构和思路的说明采用 [MIT 许可](inference/LICENSE)。

[推理接口](inference)　[模型来源](NOTICE.md)　[SHA-256 校验表](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/SHA256SUMS)　[全部下载](https://github.com/Hikari16665/nova-model-exp/releases/tag/novapred-2)

---

# NovaPRED-1

NovaPRED-1 是给 Nova 星语输入法做的联想模型。每次只猜下一个词元，最多列出五个候选。你点选其中一项，下一组候选就跟着变。

2026 年 12 月 30 日，Ultra 完成了本轮 24,819 步后训练。Large 已经开训。

## 联想准了多少？

我们留出 5,000 条聊天消息，每条都截去一段，请 Ultra 猜下一个词元。只看前三个候选，训练前有 1,078 条接上了原文，训练后有 2,350 条，**净增 1,272 条**。

**表 1　Ultra 的下一词元命中率（5,000 条）**

| 版本 | Top-1 | Top-3 | Top-5 |
| --- | ---: | ---: | ---: |
| 基座 | 13.08% | 21.56% | 26.88% |
| 12,410 步 | 33.00% | 46.72% | 53.00% |
| 24,819 步 | 33.28% | **47.00%** | 53.28% |
| 终版含规则 | 33.28% | 46.98% | 53.26% |

终版的 Top-3 命中率比基座提高了 **25.44 个百分点**（95% 置信区间 24.04～26.88）。按每条消息里最长的命中项统计，单字净增 1,250 条，两字及以上净增 22 条。

比如原文接下来是“医院”，给出“医”就算命中。如果要求一次给出“医院”这个完整的词，结果会怎样？在 3,274 个词界上，前三项猜中整词的比例从 **20.98% 提高到 25.08%**。单看两个字及以上的词，命中率从 11.10% 变为 10.64%，还没看到改善。

表 1 的前三行使用相同的候选过滤条件。最后一行启用了输入法的本机规则。前三项在这 5,000 条里少命中 1 条。另有 13 道身份问答需要把答案留给用户填写，单用模型做对了 7 道，加上规则后 13 道都通过了。

```mermaid
---
config:
  xyChart:
    width: 560
    height: 308
    plotReservedSpacePercent: 50
    xAxis:
      labelFontSize: 16
      titlePadding: 11
    yAxis:
      labelFontSize: 16
      titlePadding: 11
  themeVariables:
    xyChart:
      plotColorPalette: "#087F86,#C05621"
---
xychart-beta
    x-axis "训练进度 (%)" [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    y-axis "命中率 (%)" 0 --> 62
    bar [20.76, 44.34, 44.90, 45.03, 45.57, 45.62, 45.54, 45.77, 45.98, 46.06, 45.90]
    line [25.53, 50.19, 51.09, 51.35, 51.55, 51.84, 51.89, 52.02, 51.97, 51.91, 52.12]
```

**图 1　Ultra 的训练验证结果。** 柱形表示前三项，折线表示前五项。每隔 10% 取一个点。训练验证用的是另一批固定的 3,893 条消息，与表 1 分开计分。

大部分提升发生在训练初期。前三项命中率从 20.76% 起步，第 248 步就到了 40.66%，完成 10% 时达到 44.34%，最终为 45.90%。同一批消息里，显示五项时能命中 52.12%。

## 模型能用上前文吗？

下面三句话都停在“我得好好”。说到考试，排第一的是“复习”。换成脚扭伤，第三项就出现了“休息”。

**表 2　相同句尾下的前三个候选（Ultra 终版）**

| 已输入的文字 | 候选（按排名） |
| --- | --- |
| 下周要考试了，我得好好 | 复习、准备、加油 |
| 这次脚扭伤了，我得好好 | 休、养、休息 |
| 这个问题很复杂，我得好好 | 想、想想、思考 |

我们从表 1 的评测集中抽取 400 条消息，让模型在同一位置预测两次。一次只给最后一个词元，另一次保留前文，最多 128 个词元。

**表 3　前文对 Top-3 的影响（增幅单位为百分点）**

| 版本 | 末词元 | 含前文 | 增幅 |
| --- | ---: | ---: | ---: |
| 基座 | 5.50% | 20.00% | +14.50 |
| 12,410 步 | 29.50% | 48.25% | +18.75 |
| 24,819 步 | 31.25% | 47.75% | +16.50 |

保留前文后，终版多猜中 **66 条**，命中率提高了 16.50 个百分点（95% 置信区间 12.25～20.75）。

难点在于排除和前文相反的选项。比如同样是“大家先往”，屋里冒烟时该往外，院里下冰雹时该往里。我们另写了 26 对这样的题，允许多种接法。如果把相反的答案也列进前三项，这道题就不得分。这组题上，基座的得分率为 50.96%，终版为 35.58%。

<details>
<summary>评测方法</summary>

- 5,000 条消息来自不同文档，均未参与本轮微调。各版本使用相同的输入位置。Top-k 表示前 k 个候选中至少有一个完整词元与后文开头逐字相符，每条最多计一次。
- 整词评测使用 ICU 78 划分中文词界。3,274 个位置里有 1,532 个后接多字词，其中 297 个词无法用一个可见词元完整表示，仍计入分母。
- 情境题共 52 道。前三项里有合适的完整接法得 1 分，只有可用片段得 0.5 分。出现相反情境的完整答案时清零。得分率为总分除以 52。
- 置信区间按文档配对重抽样 8,000 次，取命中率差值的第 2.5 和 97.5 百分位数。命中率衡量的是对原文的复现程度，实际点选率还需要单独测量。

</details>

## 技术选型

我们用 PyTorch 在 Nova-1 Large 和 Ultra 上做 LoRA 微调。训练时固定原模型的权重，只训练加在注意力层上的低秩矩阵。导出时把改动合并到 GGUF 文件里，输入法只需要加载一个模型文件。

Linux 实验版已接入星语的 Fcitx 5 引擎。模型由 llama.cpp 在本机 CPU 上运行，断网也能用。

### 后训练强度

Large 在第 9,931 步结束试训。试训只调整了最后 8 层的 24 个注意力投影矩阵。本轮和 Ultra 一样，覆盖最后 16 层的 64 个投影矩阵，可训练参数量是试训时的 **5 倍**。

**表 4　Large 与 Ultra 的微调范围**

| 版本 | 层 | 参数量 | 改变量 |
| --- | --- | ---: | ---: |
| Large 试训 | 8 | 104.9 万（0.22%） | 9.58% |
| Large 本轮 | 16 | 524.3 万（1.08%） | 训练中 |
| Ultra 终版 | 16 | 734.0 万（0.49%） | 11.36% |

参数量只计参与训练的 LoRA 参数，括号内为它们占基座总参数量的比例。权重改变量只看参与微调的投影矩阵，把它们合在一起，用更新量的 Frobenius 范数除以原权重的 Frobenius 范数。
