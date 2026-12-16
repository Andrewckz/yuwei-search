# 余位表搜索页

把《9月10月余位表 9.8更新》做成一个带搜索框的静态页面：输入关键词（船名 / 日期 / 舱型 / 余量），只显示命中的记录。

## 本地预览

```bash
cd yuwei-search
python3 -m http.server 8787 --bind 127.0.0.1
# 打开 http://127.0.0.1:8787/
```

页面是纯静态的（`index.html` + `data.js`），可以直接放到任何静态托管上（GitHub Pages、Cloudflare Pages、自己的服务器等）。

## 功能

- 搜索框：空格分隔多个关键词（AND），大小写不敏感，全角半角统一
  - `share cabin 10.5` → 只看 10.5 的 Share Cabin
  - `Nusantara` / `10.26` / `3pax` / `全满` / `无船期`
- 命中文字高亮
- 月份筛选：全部 / 9月 / 10月
- 分类筛选：全部 / Superior / Deluxe / Luxury
- 搜索条件写进 URL（`?q=...&m=...&c=...`），可以直接把某次搜索结果链接发给别人

## 更新数据

1. 用新的 xlsx 覆盖 `source.xlsx`
2. 重新生成 `data.js`（需要 openpyxl）：

```bash
python3 build.py            # 读取 source.xlsx，生成 data.js
```

本机没有全局 openpyxl 时，用 DSH 自带的 Python：

```bash
/Users/andrew.cai/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 build.py
```

3. 刷新页面即可。

## 解析规则（build.py）

- 按 A..J 整行合并的大标题切分 `superior / deluxe / luxury` 三个分类
- 合并单元格的值铺满整个合并区域后再取行
- 每行拆成 9 月和 10 月两条记录（`cat, vessel, month, date, cabin, avail, state`）
- `全满` / `无船期` 合并为一条 `state=全满|无船期` 的记录
- 完全相同的记录去重（合并单元格导致的重复行）
- 日期列的 `10.3O`、`9.1O` 这类 O/0 笔误统一成 `10.30`、`9.10`
- 日期为空的续行按同船同月份继承上一行日期（如 AL FATHRAN 第 181 行、GIONA 第 430 行）
- 舱型、余量文本保持原样（例如 `41pax` 未改动）

当前生成：584 条记录（9月 142，10月 442；余位 569，全满 12，无船期 3）。
