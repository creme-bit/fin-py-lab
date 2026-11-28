# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
