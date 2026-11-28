"""
环境自检脚本（对应课程 00-1）
运行：python practice/basic/env_check.py
逐项检查 Python 版本、是否在虚拟环境中、各个依赖包是否已安装。
"""
import importlib
import sys

print("=" * 48)
print("FinPy Lab 环境自检")
print("=" * 48)

ok = True

# 1. Python 版本
major, minor = sys.version_info[:2]
if (major, minor) >= (3, 10):
    print(f"✅ Python 版本 {major}.{minor}")
else:
    print(f"⚠️ Python 版本 {major}.{minor}，建议 3.10 ~ 3.12")
    ok = False

# 2. 是否在虚拟环境里（venv 或 conda）
in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix) or "conda" in sys.prefix.lower()
print(("✅ 已在虚拟环境中：" if in_venv else "⚠️ 未检测到虚拟环境（建议先激活 .venv 或 conda 环境）：") + sys.prefix)

# 3. 依赖包
packages = ["numpy", "pandas", "sklearn", "matplotlib", "lightgbm"]
for name in packages:
    try:
        mod = importlib.import_module(name)
        print(f"✅ {name:<11} {getattr(mod, '__version__', '')}")
    except ImportError:
        print(f"❌ {name:<11} 未安装 → 运行：pip install -r requirements.txt")
        ok = False
    except Exception as e:  # 装上了但导入失败，例如 Mac 上 lightgbm 缺少 libomp（OSError）
        print(f"❌ {name:<11} 已安装但无法导入：{type(e).__name__}: {str(e)[:120]}")
        if name == "lightgbm" and sys.platform == "darwin":
            print("   → Mac 上通常是缺少 OpenMP：先装 Homebrew（brew.sh），再运行 brew install libomp")
        ok = False

print("=" * 48)
print("🎉 环境就绪，可以开始学习了！" if ok else "请按上面的提示处理后重新运行本脚本。")
