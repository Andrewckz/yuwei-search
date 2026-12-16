# 余位表搜索页

把《9月10月余位表》做成一个带搜索框的静态页面：输入关键词（船名 / 日期 / 舱型 / 余量），只显示命中的记录。

线上地址：https://andrewckz.github.io/yuwei-search/

## 更新数据（GitHub 网页，推荐，不用跑任何命令）

1. 打开仓库 https://github.com/Andrewckz/yuwei-search
2. 点右上「Add file」→「Upload files」
3. 把新的 xlsx 拖进去，文件名改成 **`source.xlsx`**（与仓库里同名，会覆盖旧文件），点「Commit changes」
4. 等约 1 分钟 GitHub Pages 部署完成，刷新页面即可

页面每次打开时会直接读取仓库里的 `source.xlsx` 并在浏览器里解析（SheetJS），所以**只换 xlsx 就够了**，不需要重新生成 `data.js`。

新表请保持和现在一样的结构：第 1 行大标题（superior/deluxe/luxury …余位）、第 2 行「9月 / 余量 / 10月 / 余量」、每行左边 9 月右边 10 月、同样的合并单元格方式。如果结构有变化，告诉我，我调整解析逻辑。

也可以把新表放到你的下载文件夹然后找我，我来替你传。

## 本地预览

```bash
cd yuwei-search
python3 -m http.server 8787 --bind 127.0.0.1
# 打开 http://127.0.0.1:8787/
```

## 功能

- 搜索框：空格分隔多个关键词（AND），大小写不敏感，全角半角统一
  - `share cabin 10.5` → 只看 10.5 的 Share Cabin
  - `Nusantara` / `10.26` / `3pax` / `全满` / `无船期`
- 命中文字高亮
- 月份筛选：全部 / 9月 / 10月
- 分类筛选：全部 / Superior / Deluxe / Luxury
- 搜索条件写进 URL（`?q=...&m=...&c=...`），可以直接把某次搜索结果链接发给别人

## 文件说明

- `source.xlsx` — 数据源（唯一需要更新的文件）
- `index.html` — 页面、搜索/筛选逻辑、在浏览器里解析 xlsx
- `xlsx.full.min.js` — SheetJS（浏览器端解析 xlsx）
- `build.py`、`data.js` — 旧的本地生成方案，保留备用（页面已不再依赖）

## 解析规则（index.html 内的 JS 与 build.py 保持一致）

- 按 A..J 整行合并的大标题切分 `superior / deluxe / luxury` 三个分类
- 合并单元格的值铺满整个合并区域后再取行
- 每行拆成 9 月和 10 月两条记录（`cat, vessel, month, date, cabin, avail, state`）
- `全满` / `无船期` 合并为一条 `state=全满|无船期` 的记录
- 完全相同的记录去重（合并单元格导致的重复行）
- 日期列的 `10.3O`、`9.1O` 这类 O/0 笔误统一成 `10.30`、`9.10`
- 日期为空的续行按同船同月份继承上一行日期（如 AL FATHRAN 第 181 行、GIONA 第 430 行）
- 舱型、余量文本保持原样（例如 `41pax` 未改动）

当前数据：584 条记录（9月 142，10月 442；余位 569，全满 12，无船期 3）。

## 飞书多维表格版

- 公开链接（免登录，只读）：https://my.feishu.cn/wiki/HR4rwykwZixjYJkDeXtcuA6en2e?from=from_copylink
- 表格视图：`?table=tbl6517SLjovfA0S&view=vew3HZKLVu`
- 584 条记录，字段：分类 / 船名 / 月份 / 日期 / 舱型 / 余量 / 状态
- 访客用法：「筛选」→ 添加条件（如 舱型 包含 share cabin）→ 只显示匹配行；
  工具栏放大镜「查找」只做高亮跳转，不过滤行。

## 腾讯 EdgeOne Makers 版（国内访问用这个）

- 公开链接（免登录，只读）：https://electric-emerald-zgvsbe1q.edgeone.dev/
- 部署方式：pages.edgeone.ai → Drop → 上传 `yuwei-search-site.zip`（含 index.html / xlsx.full.min.js / source.xlsx / data.js）
- 更新：登录 pages.edgeone.ai，在项目列表点「更新」重新上传新的 zip；
  或在控制台把项目和 GitHub 仓库 `Andrewckz/yuwei-search` 关联，push 后自动部署
- 需要自定义域名时在项目「域名」里绑定（走国内加速通常要域名已备案）
