# 资源池检索站

个人资源池的在线检索页面：汇集全网收集的资源目录条目，可按关键词、分类、授权类型筛选搜索。

- 条目数：9,745 条（覆盖 51 个分类，数据来源为本地 research_notes 各批次目录）
- 在线地址（GitHub Pages）：https://yww125206-ux.github.io/resource-pool/

## 文件说明

- `index.html` — 检索站单页（数据内嵌，打开即用）
- `entries.json` — 全部条目的结构化数据
- `build.py` / `gen_site.py` — 从各批次 catalog.md 解析并生成站点的脚本

每条条目均标注授权类型（可商用 / 需署名 / 仅个人 / 待核实）与核验等级；未核实的条目默认标为「待核实」。
