#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026-2027 Hikari16665
"""NovaPRED-2 系列本机单词元联想。仅使用 Python 标准库和 llama-server。"""

import argparse
from http.client import HTTPConnection, HTTPException
import json
import math
import os
import re
from pathlib import Path
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import time

import language_rules as lang
from personal import category, unresolved_field
from pl_schema import (CATEGORY_IDS, MARKER_IDS,
                       check_tokenizer, field_placeholder)


DEFAULT_MODEL = Path(__file__).resolve().with_name("NovaPRED-2.2M-Q8_0.gguf")
HOST = "127.0.0.1"
BOS, NEWLINE = 46059, 198
CONTEXT = 128
MAX_K = 32


def candidates(items, k):
    """保留原词元的完整字节，包括英文词前的空格。只从当前步的分布中挑选。"""
    result = []
    seen = set()
    for item in items:
        token_id = item["id"]
        if (not 0 <= token_id < BOS or token_id in MARKER_IDS or item.get("category")
                or item.get("auto_commit") is False or "placeholder" in str(item.get("type", ""))):
            continue
        try:
            text = bytes(item["bytes"]).decode("utf-8", errors="strict")
        except (TypeError, ValueError):
            continue
        if (not text.isprintable() or not any(c.isalnum() for c in text)
                or re.fullmatch(r"__[A-Za-z][A-Za-z0-9_]*__", text.strip())
                or text in seen or not math.isfinite(item["logprob"])):
            continue
        seen.add(text)
        result.append({"rank": len(result) + 1, "id": token_id, "text": text,
                       "logprob": item["logprob"]})
        if len(result) == k:
            break
    return result


class Predictor:
    """用 with Predictor(model) as p 打开本机模型，调用 p.predict(前文, k)。"""

    def __init__(self, model=DEFAULT_MODEL):
        self.model = Path(model).expanduser().resolve()
        self.server = None

    def __enter__(self):
        if not self.model.is_file():
            raise RuntimeError(f"找不到模型 {self.model}，请用 --model 指定 GGUF 文件。")
        executable = shutil.which("llama-server")
        if not executable:
            raise RuntimeError("找不到 llama-server，请先安装 llama.cpp 并将其加入 PATH。")
        with socket.socket() as listener:
            listener.bind((HOST, 0))
            self.port = listener.getsockname()[1]
        self.key = secrets.token_hex(24)
        threads = str(max(1, min(int(os.environ.get("NOVA_CPU_THREADS", "6")), os.cpu_count() or 1)))
        # 屏蔽全局服务配置和代理，避免继承调试日志、远程模型或远程算力设置。
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("LLAMA_") and not k.lower().endswith("_proxy")}
        cmd = [executable, "-m", str(self.model), "--host", HOST,
               "--port", str(self.port), "--api-key", self.key, "-np", "1",
               "-ngl", "0", "-t", threads, "-tb", threads, "-c", "256",
               "--no-warmup", "--no-webui", "--offline", "--log-disable",
               "--cache-ram", "0", "--no-cache-prompt"]
        try:
            self.server = subprocess.Popen(
                cmd, env=env, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            deadline = time.monotonic() + 60
            while self.server.poll() is None and time.monotonic() < deadline:
                try:
                    if self._request("/health", timeout=1).get("status") == "ok":
                        break
                except (OSError, HTTPException):
                    pass
                time.sleep(0.1)
            else:
                raise RuntimeError("模型启动失败。请检查 GGUF 文件和 llama-server（测试版本 8581）。")
            if (self._encode("<|endoftext|>", special=True) != [BOS]
                    or self._encode("\n") != [NEWLINE]):
                raise RuntimeError("词表不匹配，请使用 NovaPRED-2 系列的配套模型。")
            check_tokenizer(self._encode)
            if any(self._encode(word) != [idx] for word, idx in lang.IDS.items()):
                raise RuntimeError("用字建议与当前词表不匹配。")
            return self
        except BaseException:
            self.close()
            raise

    def close(self):
        if self.server is not None:
            if self.server.poll() is None:
                self.server.terminate()
                try:
                    self.server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.server.kill()
                    self.server.wait()
            self.server = None

    def __exit__(self, *exc):
        self.close()

    def _request(self, route, body=None, timeout=30):
        # 直连回环地址，不使用系统 HTTP 代理，也不跟随重定向。
        conn = HTTPConnection(HOST, self.port, timeout=timeout)
        try:
            data = None if body is None else json.dumps(body).encode("utf-8")
            conn.request("GET" if body is None else "POST", route, data,
                         {"Content-Type": "application/json",
                          "Authorization": "Bearer " + self.key})
            response = conn.getresponse()
            if response.status == 503 and route == "/health":
                return {}
            if response.status != 200:
                raise RuntimeError(f"本机 llama-server 返回 HTTP {response.status}。")
            return json.loads(response.read())
        finally:
            conn.close()

    def _encode(self, text, special=False):
        return self._request("/tokenize", {"content": text, "add_special": False,
                                           "parse_special": special})["tokens"]

    def predict(self, text, k=3):
        if not 1 <= k <= MAX_K:
            raise ValueError(f"-k 必须在 1 到 {MAX_K} 之间。")
        if not text.strip():
            return []
        # 不读取模型的猜测。只展示一个待填位置，即使 k 大于 1 也不补候选。
        slot = category(text)
        if slot in CATEGORY_IDS:
            return [field_placeholder(slot)]
        if slot or unresolved_field(text):
            return []
        items = self._distribution(text, k)
        word = lang.suggest(text)
        if not word:
            visible = candidates(items, k)
            for rank, item in enumerate(items[:min(k, 3)], 1):
                char = bytes(item["bytes"]).decode("utf-8", "replace")
                if (lang.allow_mark(text, rank, item["id"], char) and math.isfinite(item["logprob"])
                        and not item.get("category") and item.get("auto_commit") is not False
                        and "placeholder" not in str(item.get("type", ""))):
                    # Preserve original model ordering after ordinary visibility filters.
                    at = len(candidates(items[:rank-1], k))
                    visible.insert(at, dict(id=item["id"], text=char, source="model_punctuation",
                                            logprob=item["logprob"]))
                    return [dict(v, rank=i) for i,v in enumerate(visible[:k], 1)]
            return visible
        # 先验规则没有模型概率。补齐被排除的同音字，不调用第二次生成。
        first = {"id": lang.IDS[word], "text": word, "rank": 1,
                 "logprob": None, "source": "language_rule"}
        other = [v for v in candidates(items, k+3) if not lang.conflicts(word, v["text"])]
        return [first] + [dict(v, rank=i) for i, v in enumerate(other[:k-1], 2)]

    def _distribution(self, text, k):
        # BOS 和换行单独拼入，前文按普通文本分词，禁止解析特殊标记。
        prompt = [BOS, NEWLINE] + self._encode(text)[-CONTEXT:]
        data = self._request("/completion", {
            "prompt": prompt, "n_predict": 1, "n_probs": max(64, 4 * k),
            # 8581 在采样到不完整 UTF-8 片段时会丢弃整组概率。将服务自己的
            # 采样限制为一个 ASCII 字符并丢弃该字符。候选只读采样前的原始
            # top_logprobs，语法约束不参与排名，也不会发起下一步生成。
            "post_sampling_probs": False, "grammar": 'root ::= "A"', "temperature": 0.0,
            "repeat_penalty": 1.0, "cache_prompt": False,
            "seed": 42, "stream": False, "return_tokens": True,
        })
        steps = data.get("completion_probabilities", [])
        if not steps:
            return []
        if data["tokens_predicted"] != 1 or len(steps) != 1:
            raise RuntimeError("本机服务未返回单步结果，请检查 llama-server 版本。")
        return steps[0]["top_logprobs"]


class HelpFormatter(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, prefix="用法  ")


def parse_args():
    parser = argparse.ArgumentParser(
        formatter_class=HelpFormatter,
        usage="%(prog)s [--model 模型路径] [-k 数量] [--scores] [--json] [前文]",
        description="给出下一个词元的候选。一个词元可以包含一个字、多个字或英文片段。",
        epilog='例如 python3 predict.py "今天天气"。省略前文可连续输入，每行独立，按 Ctrl+D 退出。身份占位符只供提示，需手动填写。',
        add_help=False)
    parser._positionals.title = "输入"
    parser._optionals.title = "选项"
    parser.add_argument("text", metavar="前文", nargs="?", help="含空格时请用引号括起来")
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL, metavar="路径",
                        help=f"默认使用脚本同目录的 {DEFAULT_MODEL.name}")
    parser.add_argument("-k", type=int, default=3, metavar="数量",
                        help=f"最多返回几个候选，默认 3，可选 1 到 {MAX_K}")
    parser.add_argument("--json", action="store_true", help="每行一个 JSON 数组，含顺序、编号和候选文本")
    parser.add_argument("--scores", action="store_true", help="普通输出中显示模型对数概率，规则建议无概率值")
    parser.add_argument("-h", "--help", action="help", help="显示本页帮助")
    args = parser.parse_args()
    if not 1 <= args.k <= MAX_K:
        parser.error(f"-k 必须在 1 到 {MAX_K} 之间。")
    return args


def main():
    args = parse_args()
    interactive = args.text is None and sys.stdin.isatty()
    if interactive:
        print("逐行输入前文，按回车查看候选。按 Ctrl+D 或 Ctrl+C 退出。", file=sys.stderr)
    with Predictor(args.model) as model:
        for line in ([args.text] if args.text is not None else sys.stdin):
            result = model.predict(line.rstrip("\r\n"), args.k)
            if args.json:
                print(json.dumps(result, ensure_ascii=False), flush=True)
            else:
                entries = []
                for item in result:
                    fragment = json.dumps(item["text"], ensure_ascii=False)
                    entry = f"{item['rank']}. {fragment} (ID {item['id']})"
                    if item.get("auto_commit") is False:
                        entry += " [待填写，不自动上屏]"
                    if item.get("source") == "language_rule":
                        entry += " [用字建议]"
                    if args.scores and item["logprob"] is not None:
                        entry += f" {item['logprob']:.4f}"
                    entries.append(entry)
                print("   ".join(entries) or "暂无候选", flush=True)


def stop(signum, frame):
    raise SystemExit(128 + signum)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop)
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, stop)
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except (RuntimeError, OSError) as exc:
        sys.exit(f"无法联想。{exc}")
    except (HTTPException, KeyError, IndexError, TypeError, ValueError):
        sys.exit("无法解析本机响应，请检查 llama-server 版本和模型文件。")
