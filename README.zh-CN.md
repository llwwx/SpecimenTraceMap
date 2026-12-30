<div align="center">

<img src="assets/banner.zh-CN.svg" alt="SpecimenTraceMap · 同一件标本，两台仪器" width="100%">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/SpecimenTraceMap/actions/workflows/ci.yml)

</div>

**按馆藏和标本编号追溯光谱，排查标签冲突、重复光谱与跨仪器的训练测试集泄漏。**

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

## 一分钟试跑

[splits.csv](examples/splits.csv) 中，光谱 `x` 和 `y` 的仪器及编号均不同，却来自集合 A 的同一标本 1，分别进入了训练集和测试集。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python specimentracemap.py examples/splits.json --json
```

[输入](examples/splits.json) → [完整报告](examples/splits.report.json)，`REVIEW`，退出码 `1`。

<details>
<summary>查看 JSON 示例</summary>

输入

```json
{"csv":"splits.csv","aliases":{"Qtz":"Quartz"},"split_column":"partition"}
```

报告中的 `summary`

```json
{"specimens":2,"unique_spectra":3,"label_conflicts":0,"duplicate_spectra":0,"split_conflicts":1}
```

</details>

<img src="assets/concept.zh-CN.svg" alt="光谱 x 与 y 来自不同仪器，却同属 A 馆藏的 1 号标本，分别落在训练集和测试集。B 馆藏的 1 号是另一件标本。" width="100%">

> 按标本核对分区。Qtz 会归一为 Quartz，本例需要复核的是数据划分，材料标签一致。

## 按什么单位检查划分

将 `split_column` 设为 CSV 中划分列的完整表头，且不得与五个身份字段重名。此时每行都需填写非空划分名。程序去掉首尾空白，按大小写区分划分名，`details.split_conflicts` 对每个跨组的 `(collection, specimen)` 只列一项。

同一划分内允许多台仪器测量同一标本。集合 B 的标本 1 与 A 的标本 1 单独计算。材料别名不会合并标本身份。若实验有意按光谱拆分，可省略此选项。工具无法自动识别使用不同编号的同一实物。

## 为什么用 SpecimenTraceMap

- 别名被误作新材料。
- 光谱编号重复。
- 同一标本的标签冲突。

## 工作原理

按集合与标本编号分组，用显式别名统一材料标签。核对同一标本的材料是否一致，并在集合内检查重复光谱编号及其关联的标本、材料和仪器信息。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python specimentracemap.py examples/clean.json
python -m pip install .
specimentracemap examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
specimentracemap examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="SpecimenTraceMap 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from specimentracemap import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["csv"] = "flagged.csv"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "specimens": 2,
  "unique_spectra": 2,
  "label_conflicts": 1,
  "duplicate_spectra": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
specimentracemap examples/clean.json --json > report.json
```

## 输入与输出

`csv` 使用相对路径，必须包含 `collection`、`specimen`、`spectrum`、`material` 和 `instrument` 五列，身份字段不得缺失或留空。`aliases` 将材料名称精确映射到规范标签。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `csv` | `clean.csv` | `flagged.csv` |
| `aliases` | 对象 (1) | 对象 (1) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `specimens` | `2` | `2` |
| `unique_spectra` | `3` | `2` |
| `label_conflicts` | `0` | `1` |
| `duplicate_spectra` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
specimentracemap [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

标识仅在所属集合中比较。仅仪器不同不会引发冲突。工具不能从相似光谱推断两个标本等价，也不能据此鉴定材料。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
