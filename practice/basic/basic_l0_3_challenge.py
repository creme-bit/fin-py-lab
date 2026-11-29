# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

price = 12.5
shares = 300

amount = None      # 用 * 算出 price 乘以 shares
is_big = None      # 用 > 判断 amount 是否大于 3000（结果是 True 或 False）
lots = None        # 用 // 算出 shares 是几手（1 手 = 100 股）
codes = None       # 用 [ ] 建一个列表，放入两段文字 "600001" 和 "000002"
first = None       # 用 [ ] 取出 codes 的第一个元素
holdings = None    # 用 { } 建一个字典："600001" 对应 300
label = None       # 用 f"..." 生成文字：成交额 3750.0 元

print(amount, is_big, lots, first, holdings, label)


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
assert amount == 3750.0, f"amount 应为 3750.0（12.5 * 300），你的是 {amount!r}"
assert is_big is True, f"is_big 应为 True（3750 > 3000），你的是 {is_big!r}"
assert lots == 3, f"lots 应为 3（300 // 100），你的是 {lots!r}"
assert codes == ["600001", "000002"], f"codes 应为 [\"600001\", \"000002\"]，注意要用引号，你的是 {codes!r}"
assert first == "600001", f"first 应为 \"600001\"（位置从 0 开始），你的是 {first!r}"
assert holdings == {"600001": 300}, f"holdings 应为 {{\"600001\": 300}}，你的是 {holdings!r}"
assert label == "成交额 3750.0 元", f"label 应为 \"成交额 3750.0 元\"，你的是 {label!r}"
print("✅ 全部检查通过")
