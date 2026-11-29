> 🎯 **本节目标**：（选做）在自己电脑上装好 Python、建一个干净的虚拟环境，会**运行、修改、保存**一个 `.py` 文件，并看懂最常见的报错。
> **只在网页里学习的话可以跳过这一节**。什么时候需要它：① 面试前想在真正的编辑器里限时手写代码；② 单元 C-4 想用自己的 API Key 调真实大模型；③ 以后数据变大、想用 Jupyter。

## 1. 理解：三件事分清楚

| 概念 | 一句话解释 | 类比 |
|---|---|---|
| **Python 解释器** | 读懂并执行 `.py` 文件的程序 | 播放器 |
| **`.py` 脚本** | 一个纯文本文件，里面是一行行 Python 代码 | 歌曲文件 |
| **虚拟环境（venv / conda）** | 给某个项目单独准备的一套“解释器 + 第三方包” | 每个项目一个独立的工具箱，互不干扰 |

为什么要虚拟环境？不同项目需要的 pandas 版本可能不同；装在一起迟早冲突。**一个项目一个环境**，坏了删掉重建即可。

### 本地实操清单（在你自己的电脑上做，约 30 分钟；网页学习不需要这一步）

**① 确认 Python 已安装**（打开终端：Windows 在文件夹地址栏输入 `cmd` 回车；Mac 打开「终端」）

```
python --version        # Mac 上可能要用 python3 --version
```

看到 `Python 3.10` ~ `3.12` 就可以。没有就去 python.org 下载安装，**Windows 记得勾选 “Add Python to PATH”**。

**② 先下载项目文件，再让终端“走进”项目文件夹**

网站上的课程不用下载就能学；但本地练习需要项目文件。到 GitHub 仓库页面点绿色 **Code → Download ZIP**，解压到桌面（或任意你找得到的位置）。

⚠️ **终端刚打开时，所在位置是你的“用户主文件夹”，不是桌面**，所以直接输入 `cd fin-py-lab` 会提示找不到。`cd` 只会在**当前位置**里找文件夹，要写清楚完整路径：

```
# Mac（项目在桌面上）
cd ~/Desktop/fin-py-lab

# Windows（项目在桌面上）
cd %USERPROFILE%\Desktop\fin-py-lab
# 如果提示找不到，可能桌面被 OneDrive 同步了，改用：
cd %USERPROFILE%\OneDrive\Desktop\fin-py-lab
```

> 💡 **最稳的办法**：输入 `cd` 加一个空格（先别回车），把项目文件夹**直接拖进终端窗口**，路径会自动填好，再按回车。
> 解压后的文件夹名字可能是 `fin-py-lab-main`，或者套了两层，以你实际看到的为准。

**确认走对了**：输入 `ls`（Mac）或 `dir`（Windows），列表里能看到 `index.html` 和 `requirements.txt`，就说明当前位置正确。

**③ 建虚拟环境并激活**（必须在上一步的项目文件夹里执行）

```
python -m venv .venv          # Mac 上用 python3 -m venv .venv

# Windows 激活：
.venv\Scripts\activate
# Mac / Linux 激活：
source .venv/bin/activate
```

激活成功后，命令行最前面会出现 `(.venv)`。以后每次打开新的终端窗口，都要**先 cd 进项目文件夹、再激活**一次。

> 用 Anaconda 的同学也可以：`conda create -n finpy python=3.11` → `conda activate finpy`。二选一即可，**不要混用**。

**④ 安装依赖并检查**

```
pip install -r requirements.txt
python practice/basic/env_check.py
```

`env_check.py` 会逐项告诉你 Python 版本和各个包是否装好。全部 ✅ 即完成。

> ⚠️ **安装失败怎么办？** pip 的规则是“一批里只要有一个包装不上，整批都不装”。先运行 `pip install --upgrade pip` 再重试；仍失败就看报错里的包名，单独处理它。
> Apple 芯片的 Mac 上如果 lightgbm 提示缺少 `libomp`，运行 `brew install libomp`。
> Jupyter 是可选的，单独在 `requirements-jupyter.txt` 里，不装也不影响学习。

**⑤ 运行 → 修改 → 保存 → 再运行**

1. 用 VS Code（推荐）或任意编辑器打开 `practice/basic/basic_l1_1_demo.py`；
2. 终端里运行 `python practice/basic/basic_l1_1_demo.py`，看输出；
3. 把文件里的 `name = "小明"` 改成你的名字，**Ctrl+S 保存**，再运行一次——输出变了，你就掌握了最核心的循环。

> 💡 本网站里的代码框和本地 `.py` 文件是同一套代码。**网页适合理解和快速试，本地适合真正动手**，两边都要练。

### 下面这段代码在做什么？

先**逐行读**，猜猜会输出什么，然后点「▶ 运行」验证。

```python demo
import sys                                   # 导入“系统信息”工具箱

name = "小明"                                 # 变量：给一个值起名字
daily_hours = 1.5                            # 每天学习几小时
days = 28                                    # 计划学几天

total = daily_hours * days                   # 计算
print("你好，" + name + "！")                 # print：把结果显示出来
print("计划总学习时长：", total, "小时")
print(f"{name} 每天学 {daily_hours} 小时，{days} 天共 {total} 小时")   # f-string：最常用的格式化写法

print("当前 Python 版本：", sys.version.split()[0])
# 这是注释：以 # 开头的内容，Python 不会执行，是写给人看的
```

### 看懂报错（Traceback）

报错不可怕，它在告诉你**哪一行、什么类型的错误**。读报错的顺序：**从最后一行往上看**。

```python demo
import traceback
try:                               # try / except 只是为了让演示“报错后还能把报错打印出来”，现在不用懂
    price = 10
    print("价格是", price)
    print("数量是", quantity)      # quantity 从来没定义过 → 报错
except Exception:
    traceback.print_exc()          # 把报错信息原样打印出来
```

运行后最后一行会是 `NameError: name 'quantity' is not defined`——意思是“`quantity` 这个名字没定义过”，往上一行能看到出错的**行号**。

常见报错速查：

| 报错 | 常见原因 |
|---|---|
| `NameError` | 变量名写错 / 没定义 / 大小写不一致 |
| `SyntaxError` | 少了括号、引号、冒号；用了中文标点 `（），：` |
| `IndentationError` | 缩进不对齐（Python 用缩进表示代码块） |
| `TypeError` | 类型不匹配，比如 `"价格" + 10`（文字 + 数字） |
| `ModuleNotFoundError` | 包没装，或者没激活虚拟环境 |

```quiz
{"q": "下面这段代码会输出什么？", "code": "name = \"小明\"\nhours = 1.5\nprint(name, hours * 2)", "options": ["小明 3.0", "小明3.0", "name 3.0", "小明 3"], "answer": 0, "explain": "print 用逗号隔开多个值时，中间会自动加一个空格；1.5 × 2 的结果是小数 3.0。"}
```

```quiz
{"q": "为什么建议每个项目使用独立的虚拟环境？", "options": ["能让代码运行更快", "不同项目的包和版本互不干扰，坏了可以删掉重建", "不用虚拟环境就无法运行 Python", "为了节省硬盘空间"], "answer": 1, "explain": "虚拟环境就是“一个项目一个工具箱”。面试被问到也可以这么回答。"}
```

```quiz
{"q": "运行脚本时报 `ModuleNotFoundError: No module named 'pandas'`，最可能的原因是？", "options": ["代码里有语法错误", "pandas 没装，或者装在了别的环境里（没激活虚拟环境）", "电脑内存不够", "pandas 名字写成了大写"], "answer": 1, "explain": "先看命令行前面有没有 `(.venv)`；有的话再 `pip install pandas`。"}
```

```quiz
{"q": "看到一大段红色报错（Traceback），应该先看哪里？", "options": ["第一行", "最后一行：错误类型和说明；再往上找行号", "随便看", "直接把整段复制去搜索"], "answer": 1, "explain": "最后一行告诉你“什么错”，上面的 `line X` 告诉你“哪里错”。"}
```

## 2. 仿写：改参数，看输出变化

按注释里的 TODO 修改，然后运行。

```python mimic
name = "小明"
daily_hours = 1.5
days = 28

# TODO 1：把 name 改成你的名字，daily_hours 改成 2，days 改成 30
# TODO 2：新增一个变量 lessons = 24（课程节数），并算出 hours_per_lesson = total / lessons
total = daily_hours * days

print(f"{name} 的学习计划：")
print(f"  每天 {daily_hours} 小时 × {days} 天 = {total} 小时")
# TODO 3：在下面加一行，打印每节课平均能分到多少小时（保留 1 位小数：{hours_per_lesson:.1f}）
```

再故意制造一个错误：把 `print` 写成 `prnt` 运行一次，读懂报错，再改回来。

## 3. 手写挑战

在空白处**自己写**（不要复制上面的代码）：

1. 定义变量 `name`（你的名字，字符串）、`daily_hours`（每天学习小时数，1~2 之间的数字）、`weeks = 4`；
2. 算出 `total_hours`：每周按 7 天算，`daily_hours × 7 × weeks`；
3. 用 `print` 打印一句完整的话，包含名字和总时长。

```python challenge
# 在这里写你的代码

name = None
daily_hours = None
weeks = None
total_hours = None
```

```python check
assert isinstance(name, str) and len(name) > 0, "name 应该是一个非空字符串，例如 name = \"小明\""
assert isinstance(daily_hours, (int, float)) and 1 <= daily_hours <= 2, "daily_hours 应该是 1~2 之间的数字"
assert weeks == 4, "weeks 应等于 4"
assert total_hours == daily_hours * 7 * weeks, "total_hours 应该等于 daily_hours * 7 * weeks"
print("✅ 全部检查通过")
```

```python solution
name = "小明"
daily_hours = 1.5
weeks = 4
total_hours = daily_hours * 7 * weeks
print(f"{name} 计划 {weeks} 周共学习 {total_hours} 小时")
```

## 小结

- 记住一个循环：**改代码 → 保存 → 运行 → 看输出 / 看报错 → 再改**。
- 环境问题 90% 出在“没激活虚拟环境”或“包没装”。
- 环境搭好后，可以把学过的手写挑战在本地 `.py` 里限时重写一遍——`practice/` 文件夹里每节课都有现成的练习文件，末尾自带自动检查。

> ✅ **下一步**：回到网页继续学习前置单元 0-1。以后遇到 `ModuleNotFoundError`、找不到文件夹等本地问题，随时回来查这一节。
