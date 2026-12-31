# NovaPRED-2 本机推理

安装 Python 3.11 或更新版本，把 [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) 的 `llama-server` 加入 PATH。已在 Linux 上用版本 8581 验证。Python 端只用标准库。

在 `predict.py` 所在目录运行。默认读取同目录下的 [NovaPRED-2.2M-Q8_0.gguf](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/NovaPRED-2.2M-Q8_0.gguf)。含权重的推理包已经放好了这个文件。使用其他版本时，可从[发布页](https://github.com/Hikari16665/nova-model-exp/releases/tag/novapred-2)下载对应的 GGUF，再用 `--model` 指定路径。

```bash
python3 -B predict.py -k 5 "今天晚上一起去"
python3 -B predict.py --json "我的名字是"
```

省略前文即可逐行输入。需要传入私密内容时，建议用标准输入，避免把文字留在命令行历史里。

## 接入输入法

```python
from predict import Predictor

with Predictor() as model:
    choices = model.predict("今天晚上一起去", k=5)
    for item in choices:
        print(item["rank"], item["text"])
```

在输入法运行期间可以复用同一个 `Predictor`。它在本机启动一个只监听 `127.0.0.1` 的 CPU 推理进程，退出上下文时关闭。

每次传入光标左边的文字，模型取最后 128 个词元，只向前推一步。每个候选对应一个词元，可能是一个字、一个词或英文片段。默认返回至多 3 项，`k` 可取 1 到 32。用户选中后，将选中的文字接回前文再请求下一组。用户继续打字时，丢弃旧的候选。

[predict.py](predict.py) 从采样前的概率里筛选可显示的词元，去掉残缺的 UTF-8 片段、重复项和内部标记。[language_rules.py](language_rules.py) 处理标点、的地得和他她它。结果按 `rank` 排序。模型候选带有 `logprob`，规则给出的建议和待填提示没有模型分数。

## 个人信息

[identity.py](identity.py) 和 [personal.py](personal.py) 先检查当前是否在填写个人信息。例如输入“我叫”“我是”或“我的名字是”时，只返回一个 `__self__` 提示。

| category | ID | 示例 |
| --- | ---: | --- |
| `__self__` | 563 | 我叫 |
| `__home__` | 2119 | 我的房子在 |
| `__vehicle__` | 3942 | 我的车是 |
| `__contact__` | 7596 | 我的电话是 |
| `__work__` | 17183 | 我就职于 |
| `__profile__` | 7350 | 我的生日是 |

**遇到 `auto_commit: false`，只显示待填提示。** 不要将提示写入正文、历史或用户词库。无法确定类别时收起提示，不用旧的通用标记 5907 代替。规则覆盖有限，单独加载 GGUF 时也不会执行这些检查。

类别名是接口字段，按 [pl-schema.json](pl-schema.json) 中的 ID 对接。词元 7350 的原始字节以空格开头，不能去掉。映射和词表校验见 [pl_schema.py](pl_schema.py)。

## 授权

推理代码、规则、接口定义和实现说明采用 [MIT 许可](LICENSE)。模型权重采用 [GPLv3](https://github.com/Hikari16665/nova-model-exp/releases/download/novapred-2/GPL-3.0-only.txt)。详见[模型来源与修改说明](https://github.com/Hikari16665/nova-model-exp/blob/novapred-2/NOTICE.md)。
