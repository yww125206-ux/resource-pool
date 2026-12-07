#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 _entries.pkl.json 生成单文件静态检索站 index.html（数据内嵌）"""
import json
import os

OUT_DIR = os.path.expanduser("~/workspace/resource-pool-site")

d = json.load(open(os.path.join(OUT_DIR, "_entries.pkl.json"), encoding="utf-8"))
entries, cats_map = d["entries"], d["cats"]

cat_names = sorted({e["category"] for e in entries})
cat_idx = {c: i for i, c in enumerate(cat_names)}

rows = []
for e in entries:
    desc = e["desc"][:60]
    rows.append([
        e["name"], e["url"], desc, cat_idx[e["category"]],
        e["bucket"], e["license"][:40], e["verify"], e["batch"], e["section"],
    ])

data_json = json.dumps({"cats": cat_names, "rows": rows}, ensure_ascii=False, separators=(",", ":"))
data_json = data_json.replace("</script", "<\\/script")

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>资源池检索 · Resource Pool</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; background:#f6f7f9; color:#1c2333; }
  header { background:#14213d; color:#fff; padding:18px 16px 14px; position:sticky; top:0; z-index:10; box-shadow:0 2px 8px rgba(0,0,0,.18); }
  header h1 { margin:0 0 4px; font-size:20px; letter-spacing:.5px; }
  header .sub { font-size:12px; color:#b9c4d8; }
  .controls { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
  .controls input[type=search] { flex:1 1 220px; padding:10px 12px; border-radius:8px; border:1px solid #33415e; font-size:15px; background:#fff; }
  .controls select { flex:0 1 auto; padding:10px 8px; border-radius:8px; border:1px solid #33415e; font-size:14px; background:#fff; max-width:46vw; }
  main { max-width:1100px; margin:0 auto; padding:14px 12px 40px; }
  #count { font-size:13px; color:#55607a; margin:4px 2px 12px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:10px; }
  .card { background:#fff; border:1px solid #e2e6ee; border-radius:10px; padding:12px 14px; display:flex; flex-direction:column; gap:6px; }
  .card a.name { font-size:15px; font-weight:600; color:#0b5cad; text-decoration:none; word-break:break-all; }
  .card a.name:hover { text-decoration:underline; }
  .card .desc { font-size:13px; color:#3c465c; line-height:1.55; }
  .meta { display:flex; flex-wrap:wrap; gap:5px; align-items:center; margin-top:auto; }
  .badge { font-size:11px; padding:2px 7px; border-radius:20px; border:1px solid transparent; white-space:nowrap; }
  .b-ok { background:#e5f6ec; color:#13713a; border-color:#bfe6cd; }
  .b-attr { background:#fff4d6; color:#8a5d00; border-color:#f0d48a; }
  .b-personal { background:#fdecec; color:#a02c2c; border-color:#f3c1c1; }
  .b-unknown { background:#eceff4; color:#55607a; border-color:#d3dae6; }
  .tag { font-size:11px; padding:2px 7px; border-radius:20px; background:#eef2fb; color:#33507e; white-space:nowrap; }
  .vfy { font-size:11px; padding:2px 6px; border-radius:4px; background:#14213d; color:#fff; }
  .lic { font-size:11px; color:#7a8499; }
  .src { font-size:11px; color:#9aa3b5; }
  #more { display:block; margin:18px auto 0; padding:11px 34px; font-size:14px; border:1px solid #14213d; background:#14213d; color:#fff; border-radius:8px; cursor:pointer; }
  #more[hidden] { display:none; }
  .empty { text-align:center; color:#7a8499; padding:40px 0; font-size:14px; }
  @media (max-width:560px){ .grid{ grid-template-columns:1fr; } header h1{font-size:18px;} }
</style>
</head>
<body>
<header>
  <h1>资源池检索</h1>
  <div class="sub">全网资源目录 · 共 <span id="total">0</span> 条 · 授权徽章：绿=可商用 / 黄=需署名 / 红=仅个人 / 灰=待核实</div>
  <div class="controls">
    <input type="search" id="q" placeholder="搜索名称 / 简介 / 标签，如：电梯、OCR、免费…" autocomplete="off">
    <select id="catSel"><option value="">全部类目</option></select>
    <select id="licSel">
      <option value="">全部授权</option>
      <option value="可商用">可商用</option>
      <option value="需署名">需署名</option>
      <option value="仅个人">仅个人</option>
      <option value="待核实">待核实</option>
    </select>
  </div>
</header>
<main>
  <div id="count"></div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" hidden>没有匹配的条目，换个关键词试试。</div>
  <button id="more" hidden>加载更多</button>
</main>
<script type="application/json" id="data">__DATA__</script>
<script>
(function(){
  var DATA = JSON.parse(document.getElementById('data').textContent);
  var CATS = DATA.cats, ROWS = DATA.rows;
  var qEl = document.getElementById('q'), catSel = document.getElementById('catSel'),
      licSel = document.getElementById('licSel'), grid = document.getElementById('grid'),
      countEl = document.getElementById('count'), moreBtn = document.getElementById('more'),
      emptyEl = document.getElementById('empty');
  document.getElementById('total').textContent = ROWS.length.toLocaleString();
  CATS.forEach(function(c, i){
    var o = document.createElement('option'); o.value = i; o.textContent = c; catSel.appendChild(o);
  });
  // 预建搜索文本
  var HAY = ROWS.map(function(r){
    return (r[0] + ' ' + r[1] + ' ' + r[2] + ' ' + CATS[r[3]] + ' ' + r[5] + ' ' + r[7] + ' ' + r[8]).toLowerCase();
  });
  var filtered = ROWS.map(function(_, i){ return i; }), shown = 0, PAGE = 100;
  var BC = { '可商用':'b-ok', '需署名':'b-attr', '仅个人':'b-personal', '待核实':'b-unknown' };
  function esc(s){ return String(s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function cardHTML(r){
    var h = '<div class="card"><a class="name" href="' + esc(r[1]) + '" target="_blank" rel="noopener">' + esc(r[0]) + '</a>';
    if (r[2]) h += '<div class="desc">' + esc(r[2]) + '</div>';
    h += '<div class="meta"><span class="badge ' + (BC[r[4]] || 'b-unknown') + '">' + esc(r[4]) + '</span>'
       + '<span class="tag">' + esc(CATS[r[3]]) + '</span>';
    if (r[6]) h += '<span class="vfy" title="验活等级">验活 ' + esc(r[6]) + '</span>';
    h += '</div>';
    if (r[5]) h += '<div class="lic">授权：' + esc(r[5]) + '</div>';
    h += '<div class="src">来源：' + esc(r[7]) + (r[8] ? ' · ' + esc(r[8]) : '') + '</div></div>';
    return h;
  }
  function renderMore(){
    var end = Math.min(shown + PAGE, filtered.length), html = '';
    for (var k = shown; k < end; k++) html += cardHTML(ROWS[filtered[k]]);
    grid.insertAdjacentHTML('beforeend', html);
    shown = end;
    moreBtn.hidden = shown >= filtered.length;
    emptyEl.hidden = filtered.length > 0;
    countEl.textContent = '匹配 ' + filtered.length.toLocaleString() + ' 条' + (shown < filtered.length ? '，已显示 ' + shown + ' 条' : '');
  }
  function apply(){
    var q = qEl.value.trim().toLowerCase();
    var terms = q ? q.split(/\\s+/) : [];
    var cat = catSel.value, lic = licSel.value;
    filtered = [];
    for (var i = 0; i < ROWS.length; i++){
      var r = ROWS[i];
      if (cat !== '' && r[3] !== Number(cat)) continue;
      if (lic !== '' && r[4] !== lic) continue;
      if (terms.length){
        var hay = HAY[i], ok = true;
        for (var t = 0; t < terms.length; t++){ if (hay.indexOf(terms[t]) === -1){ ok = false; break; } }
        if (!ok) continue;
      }
      filtered.push(i);
    }
    grid.innerHTML = ''; shown = 0; renderMore();
  }
  var timer = null;
  qEl.addEventListener('input', function(){ clearTimeout(timer); timer = setTimeout(apply, 160); });
  catSel.addEventListener('change', apply);
  licSel.addEventListener('change', apply);
  moreBtn.addEventListener('click', renderMore);
  apply();
})();
</script>
</body>
</html>
"""

html = HTML.replace("__DATA__", data_json)
with open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8") as fh:
    fh.write(html)
print("entries:", len(rows), "| html bytes:", len(html.encode("utf-8")))
