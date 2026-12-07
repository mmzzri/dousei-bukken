#!/usr/bin/env python3
"""data.json から GitHub Pages 用 index.html を生成する。
STAR_DB_URL は Firebase Realtime Database のベースURL（__STAR_DB_URL__ は未設定プレースホルダ）。"""
import json, pathlib

HERE = pathlib.Path(__file__).parent
data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
data_js = json.dumps(data, ensure_ascii=False)
STAR_DB_URL = "https://dousei-bukken-stars-default-rtdb.asia-southeast1.firebasedatabase.app"
FIREBASE_API_KEY = "AIzaSyDbiBXOg9uBYjnv2pW5LyimiEBwzTXastA"

TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>同棲物件の候補リスト</title>
<style>
  :root{
    --bg:#FAF7F1; --card:#FFFFFF; --ink:#2B2620; --sub:#7A7264; --line:#E7DFD2;
    --ok:#2E7D4F; --okbg:#E7F3EC; --ask:#9A6B12; --askbg:#FBF1DA; --sub2:#6B7280; --sub2bg:#EFF1F4;
    --new:#C2410C; --newbg:#FDEBDD; --room:#1D4ED8; --roombg:#E3EBFD; --upd:#6D28D9; --updbg:#EFE7FC;
    --star:#E8A812; --danger:#C62828;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font-family:"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans JP",sans-serif;-webkit-text-size-adjust:100%}
  .wrap{max-width:860px;margin:0 auto;padding:20px 14px 60px}
  header h1{font-size:22px;margin:4px 0 6px;letter-spacing:.02em}
  .meta{color:var(--sub);font-size:13px;line-height:1.7}
  .meta b{color:var(--ink)}
  .hint{font-size:12px;color:var(--sub);margin-top:2px}
  .changes{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:16px 0}
  .changes h2{font-size:14px;margin:0 0 8px}
  .changes .row{font-size:13px;line-height:1.8}
  .ranking{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:16px 0}
  .ranking h2{font-size:14px;margin:0 0 4px}
  .ranking .cap{font-size:12px;color:var(--sub);margin:0 0 8px;line-height:1.6}
  .ranking .rrow{display:flex;gap:8px;align-items:baseline;padding:6px 0;border-top:1px dashed var(--line);font-size:13px;line-height:1.6}
  .ranking .rk{font-weight:700;color:var(--new);min-width:22px}
  .ranking .rname{font-weight:700}
  .ranking a{color:var(--room);text-decoration:none}
  .filters{position:sticky;top:0;background:var(--bg);padding:10px 0 8px;z-index:5}
  .chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}
  .chip{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:6px 12px;font-size:13px;cursor:pointer;color:var(--ink)}
  .chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}
  .chip.star.on{background:var(--star);border-color:var(--star);color:#fff}
  .search{width:100%;padding:9px 12px;border:1px solid var(--line);border-radius:10px;font-size:14px;background:var(--card)}
  .bldg{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 14px 8px;margin:12px 0}
  .bldg h3{font-size:16px;margin:0 0 2px}
  .bldg .loc{font-size:12.5px;color:var(--sub);line-height:1.6}
  .room{border-top:1px dashed var(--line);padding:10px 0 8px;margin-top:10px;position:relative}
  .room:first-of-type{border-top:none;margin-top:6px}
  .roomtop{display:flex;align-items:flex-start;gap:8px}
  .roomname{font-weight:700;font-size:14.5px}
  .badges{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}
  .badge{font-size:11px;padding:2px 8px;border-radius:999px;font-weight:600}
  .b-ok{background:var(--okbg);color:var(--ok)} .b-ask{background:var(--askbg);color:var(--ask)} .b-sub{background:var(--sub2bg);color:var(--sub2)}
  .b-new{background:var(--newbg);color:var(--new)} .b-room{background:var(--roombg);color:var(--room)} .b-upd{background:var(--updbg);color:var(--upd)}
  .price{font-size:15px;font-weight:700}
  .price small{font-weight:400;color:var(--sub);font-size:12px}
  .facts{font-size:13px;color:#4A4438;line-height:1.75}
  .note{font-size:12.5px;color:var(--sub);line-height:1.7}
  .expiry{font-size:12px;color:var(--sub)}
  .expiry.soon{color:var(--ask);font-weight:700}
  .expiry.urgent{color:var(--danger);font-weight:700}
  .roombtns{margin-left:auto;flex:none;display:flex;gap:6px}
  .starbtn{flex:none;width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:#fff;font-size:22px;line-height:1;color:#CBC2B2;cursor:pointer}
  .starbtn.on{color:var(--star);border-color:var(--star);background:#FFF8E1}
  .rejectbtn{flex:none;width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:#fff;font-size:18px;line-height:1;color:#CBC2B2;cursor:pointer}
  .rejectbtn.on{color:var(--danger);border-color:var(--danger);background:#FDECEA}
  .room.rejected{opacity:.55}
  .b-reject{background:#FDECEA;color:var(--danger)}
  .ratebtns{display:flex;gap:6px;margin-top:8px}
  .raterow{display:flex;align-items:center;gap:8px;margin-top:8px}
  .raterow .ratebtns{flex:1;margin-top:0}
  .ratename{flex:none;font-size:12.5px;font-weight:700;color:var(--sub);min-width:40px}
  .ratebtn{flex:1;border:1px solid var(--line);background:#fff;border-radius:999px;padding:8px 4px;font-size:13px;font-weight:600;color:var(--sub);cursor:pointer}
  .ratebtn.on-great{background:#FFF3D6;border-color:var(--star);color:#8A6408}
  .ratebtn.on-ok{background:var(--okbg);border-color:var(--ok);color:var(--ok)}
  .ratebtn.on-notno{background:#EDF1F5;border-color:#9FB3C8;color:#54708A}
  .ratebtn.on-no{background:#FDECEA;border-color:var(--danger);color:var(--danger)}
  .b-great{background:#FFF3D6;color:#8A6408}
  .b-okrate{background:var(--okbg);color:var(--ok)}
  .b-notno{background:#EDF1F5;color:#54708A}
  .memo{width:100%;margin-top:8px;border:1px solid var(--line);border-radius:10px;padding:8px 10px;font-size:13px;font-family:inherit;line-height:1.6;background:#FFFDF8;resize:vertical;min-height:38px;color:var(--ink)}
  .memolist{margin-top:8px;display:flex;flex-direction:column;gap:6px}
  .memoitem{display:flex;gap:8px;align-items:flex-start;background:#FFFDF8;border:1px solid var(--line);border-radius:10px;padding:7px 10px}
  .memotext{flex:1;font-size:13px;line-height:1.6;white-space:pre-wrap;word-break:break-word}
  .memodate{flex:none;font-size:11px;color:var(--sub);padding-top:2px}
  .memodel{flex:none;border:none;background:none;color:#CBC2B2;font-size:14px;cursor:pointer;padding:0 2px;line-height:1.4}
  .memopost{display:flex;gap:6px;margin-top:8px}
  .memoinput{flex:1;border:1px solid var(--line);border-radius:10px;padding:8px 10px;font-size:13px;font-family:inherit;line-height:1.5;background:#fff;resize:vertical;min-height:38px;color:var(--ink)}
  .memobtn{flex:none;border:1px solid var(--ink);background:var(--ink);color:#fff;border-radius:10px;padding:0 16px;font-size:13px;font-weight:600;cursor:pointer}
  .srclink{display:inline-block;margin-top:4px;font-size:12.5px;color:var(--room);text-decoration:none;border:1px solid var(--roombg);padding:4px 10px;border-radius:8px;background:#F5F8FF}
  .floorplan{margin-top:8px}
  .floorplan img{display:block;width:100%;max-width:340px;height:auto;border:1px solid var(--line);border-radius:10px;background:#fff}
  .floorplan .fpcap{font-size:11.5px;color:var(--sub);margin-top:3px}
  .empty{color:var(--sub);text-align:center;padding:30px 0;font-size:14px}
  footer{color:var(--sub);font-size:12px;text-align:center;margin-top:28px;line-height:1.8}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>同棲物件の候補リスト</h1>
    <div class="meta" id="summary"></div>
    <div class="hint">評価は駿太・万柚子それぞれ付けられます。メモは1つの物件に何個でも書けて、「投稿」ボタンで追加されます。どちらも二人の画面で共有されます。両方「ナシ」になった物件だけ一覧から隠れます（「なしも表示」を押すと戻せます）。</div>
  </header>

  <section class="changes" id="changes"></section>

  <section class="ranking" id="ranking"></section>

  <div class="filters">
    <div class="chips" id="statusChips">
      <button class="chip on" data-status="">すべて</button>
      <button class="chip" data-status="全条件クリア">全条件クリア</button>
      <button class="chip" data-status="要問合せ">要問合せ</button>
      <button class="chip" data-status="予備">予備</button>
      <button class="chip star" id="starChip">めちゃ良いのみ</button>
      <button class="chip" id="tokyoChip">東京のみ</button>
      <button class="chip" id="rejectChip">なしも表示</button>
    </div>
    <div class="chips" id="changeChips">
      <button class="chip on" data-change="">変更：すべて</button>
      <button class="chip" data-change="new">新規のみ</button>
      <button class="chip" data-change="room">別部屋追加のみ</button>
      <button class="chip" data-change="upd">情報更新のみ</button>
    </div>
    <input class="search" id="search" type="search" placeholder="建物名・エリア・駅で検索">
  </div>

  <main id="list"></main>
  <div class="empty" id="empty" style="display:none">条件に合う物件がありません</div>

  <footer>条件：蒲田まで電車で1時間以内（良い物件は1時間15分まで）／家賃＋管理費は14万円が目標（良い物件は16万円まで）／2DK以上／独立洗面台・ウォシュレット（後付け可も含む）・ガス2口以上（ガス栓のみも可）／普通借家<br>掲載期限は募集サイト側の表示に基づきます。最新の募集状況は各リンク先でご確認ください。</footer>
</div>

<script>
const DATA = __DATA_JSON__;
const DB_URL = "__STAR_DB_URL__";
const STAR_URL = DB_URL.includes("__STAR") ? null : DB_URL.replace(/\/$/,"") + "/stars.json";
const REJECT_URL = DB_URL.includes("__STAR") ? null : DB_URL.replace(/\/$/,"") + "/rejects.json";
const RATINGS_URL = DB_URL.includes("__STAR") ? null : DB_URL.replace(/\/$/,"") + "/ratings2.json";
const MEMOS_URL = DB_URL.includes("__STAR") ? null : DB_URL.replace(/\/$/,"") + "/memos.json";
const MEMODEL_URL = DB_URL.includes("__STAR") ? null : DB_URL.replace(/\/$/,"") + "/memodel.json";
const API_KEY = "__FIREBASE_API_KEY__";
const LS_KEY = "dousei-bukken-stars-v1";
const LS_RKEY = "dousei-bukken-rejects-v1";
const LS_RTKEY = "dousei-bukken-ratings2-v1";
const LS_MKEY = "dousei-bukken-memos-v1";
const LS_MDKEY = "dousei-bukken-memodel-v1";

let stars = {};
try { stars = JSON.parse(localStorage.getItem(LS_KEY) || "{}") || {}; } catch(e){ stars = {}; }
let rejects = {};
try { rejects = JSON.parse(localStorage.getItem(LS_RKEY) || "{}") || {}; } catch(e){ rejects = {}; }
let ratings2 = {};
try { ratings2 = JSON.parse(localStorage.getItem(LS_RTKEY) || "{}") || {}; } catch(e){ ratings2 = {}; }
function normalizeMemos(obj){
  const out = {};
  if (!obj || typeof obj !== "object") return out;
  for (const k of Object.keys(obj)){
    const v = obj[k];
    if (typeof v === "string"){ if (v) out[k] = [{id:"legacy-" + k, t:v, ts:0}]; }
    else if (Array.isArray(v)) out[k] = v.filter(e => e && typeof e.t === "string" && e.id);
  }
  return out;
}
let memos = {};
try { memos = normalizeMemos(JSON.parse(localStorage.getItem(LS_MKEY) || "{}") || {}); } catch(e){ memos = {}; }
let memoDeleted = {};
try { memoDeleted = JSON.parse(localStorage.getItem(LS_MDKEY) || "{}") || {}; } catch(e){ memoDeleted = {}; }
function visibleMemos(id){
  return (memos[id] || []).filter(e => !memoDeleted[e.id]).slice().sort((a, b) => (a.ts || 0) - (b.ts || 0));
}
function memoDate(ts){
  if (!ts) return "";
  const d = new Date(ts);
  return (d.getMonth() + 1) + "/" + d.getDate() + " " + String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
}
function rateLabel(v){ return v === "great" ? "めちゃ良い" : (v === "ok" ? "アリ" : (v === "notno" ? "ナシではない" : "ナシ")); }
function rateBadgeCls(v){ return v === "great" ? "b-great" : (v === "ok" ? "b-okrate" : (v === "notno" ? "b-notno" : "b-reject")); }
/* 二人の評価から★（どちらかが「めちゃ良い」）と非表示（両方「ナシ」）を決める */
function deriveStarReject(){
  const ns = {}, nr = {};
  for (const id of Object.keys(ratings2)){
    const r = ratings2[id] || {};
    if (r.s === "great" || r.m === "great") ns[id] = true;
    if (r.s === "no" && r.m === "no") nr[id] = true;
  }
  stars = ns; rejects = nr;
}
function escHtml(s){ return (s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }

const yen = n => (Math.round(n*10000)).toLocaleString("ja-JP");
function fmtMan(n){ return (Math.round(n*100)/100).toString(); }
function priceHTML(r){
  if (r.rent == null && r.total != null) return `<span class="price">合計 ${fmtMan(r.total)}万円</span> <small>（内訳は未確認）</small>`;
  if (r.rent == null) return `<span class="price">家賃は未確認</span>`;
  let s = `<span class="price">${fmtMan(r.total != null ? r.total : r.rent)}万円</span>`;
  if (r.fee != null) s += ` <small>（賃料${fmtMan(r.rent)}万円＋管理費${yen(r.fee)}円）</small>`;
  else s += ` <small>（賃料${fmtMan(r.rent)}万円・管理費は未確認）</small>`;
  return s;
}
function expiryHTML(r){
  if (!r.expiry) return "";
  const [y,m,d] = r.expiry.split("-").map(Number);
  const exp = new Date(y, m-1, d); const now = new Date(); now.setHours(0,0,0,0);
  const days = Math.round((exp - now)/86400000);
  let cls = "expiry", tail = "";
  if (days <= 3){ cls += " urgent"; tail = `（あと${days}日）`; }
  else if (days <= 7){ cls += " soon"; tail = `（あと${days}日）`; }
  return `<span class="${cls}">掲載期限 ${m}/${d}${tail}</span>`;
}
function badgeCls(change){
  if (!change) return "";
  if (change.startsWith("新規")) return "b-new";
  if (change === "別部屋追加") return "b-room";
  return "b-upd";
}
function statusCls(s){ return s === "全条件クリア" ? "b-ok" : (s === "要問合せ" ? "b-ask" : "b-sub"); }
function regionOf(area){
  const a = area || "";
  if (a.includes("川崎市") || a.includes("横浜市")) return "kawasaki";
  if (a.includes("さいたま市") || a.includes("埼玉県")) return "saitama";
  return "tokyo";
}
function regionRank(area){ const r = regionOf(area); return r === "tokyo" ? 0 : (r === "kawasaki" ? 1 : 2); }

function renderSummary(){
  const rooms = DATA.buildings.flatMap(b => b.rooms);
  const cnt = s => rooms.filter(r => r.status === s).length;
  document.getElementById("summary").innerHTML =
    `${DATA.updated.replace(/-/g,"/")} 時点 ・ <b>${DATA.buildings.length}棟・全${rooms.length}部屋</b>（全条件クリア ${cnt("全条件クリア")}件 ／ 要問合せ ${cnt("要問合せ")}件 ／ 予備 ${cnt("予備")}件）`;
}
function renderChanges(){
  const newTag = "新規 " + DATA.updated.slice(5).replace("-", "/");
  const groups = [[newTag,"新規"],["別部屋追加","別部屋追加"],["情報更新","情報更新"]];
  const rooms = [];
  DATA.buildings.forEach(b => b.rooms.forEach(r => rooms.push({b, r})));
  let html = "<h2>今回の変更点</h2>";
  let any = false;
  for (const [tag] of groups){
    const items = rooms.filter(x => x.r.change === tag);
    if (!items.length) continue;
    any = true;
    const names = items.map(x => x.b.name + (x.r.room ? " " + x.r.room : "")).join("、");
    html += `<div class="row"><span class="badge ${badgeCls(tag)}">${tag}</span> ${names}</div>`;
  }
  document.getElementById("changes").innerHTML = any ? html : "<h2>今回の変更点</h2><div class='row'>変更はありません</div>";
}

function computeRanking(){
  const items = [];
  DATA.buildings.forEach(b => b.rooms.forEach(r => {
    if (r.status === "予備") return;
    if (!r.size || !r.total) return;
    if (!filterShowRejects && rejects[r.id]) return;
    const note = r.note || "";
    const storage = !!r.storage || /ウォークイン|WIC|収納|クローゼット|シューズボックス/.test(note);
    const clean = /リノベ|リフォーム|新築|築浅/.test(note);
    items.push({b, r, size: r.size, unit: r.total / r.size, storage, clean, region: regionOf(b.area)});
  }));
  const bySize = [...items].sort((x, y) => y.size - x.size);
  bySize.forEach((x, i) => x.sr = i);
  const byUnit = [...items].sort((x, y) => x.unit - y.unit);
  byUnit.forEach((x, i) => x.ur = i);
  items.forEach(x => {
    x.score = x.sr + x.ur - (x.storage ? 15 : 0) - (x.clean ? 10 : 0) + (x.region === "kawasaki" ? 60 : (x.region === "saitama" ? 40 : 0));
    if (x.r.built) x.score -= Math.min(15, Math.max(0, (x.r.built - 1990) / 2));
  });
  return items.sort((a, b) => a.score - b.score).slice(0, 15);
}
function renderRanking(){
  const el = document.getElementById("ranking");
  if (!el) return;
  const items = computeRanking();
  let html = "<h2>おすすめランキング（広さ・コスパ・収納・綺麗さ）</h2><p class='cap'>広さと㎡単価を中心に、収納・リノベ等の情報を加味しています。東京を優先し、神奈川・埼玉は順位を下げています。蒲田までの時間は順位に入れていません。</p>";
  items.forEach((x, i) => {
    html += `<div class="rrow"><span class="rk">${i + 1}</span><div><span class="rname">${x.b.name}${x.r.room ? " " + x.r.room : ""}</span> <span class="badge ${statusCls(x.r.status)}">${x.r.status}</span><br>${x.b.area || ""} ・ ${x.r.layout || ""} ${x.size}㎡ ・ ${fmtMan(x.r.total)}万円${x.storage ? " ・ 収納あり" : ""}${x.clean ? " ・ リノベ/新築系" : ""} ${x.r.url ? `<a href="${x.r.url}" target="_blank" rel="noopener">掲載ページ</a>` : ""}</div></div>`;
  });
  el.innerHTML = html;
}

let filterStatus = "", filterStar = false, filterText = "", filterTokyo = false, filterChange = "", filterShowRejects = false;
function roomMatches(b, r){
  if (!filterShowRejects && rejects[r.id]) return false;
  if (filterChange === "new" && !(r.change && r.change.startsWith("新規"))) return false;
  if (filterChange === "room" && r.change !== "別部屋追加") return false;
  if (filterChange === "upd" && r.change !== "情報更新") return false;
  if (filterTokyo && regionOf(b.area) !== "tokyo") return false;
  if (filterStatus && r.status !== filterStatus) return false;
  if (filterStar && !stars[r.id]) return false;
  if (filterText){
    const hay = (b.name + " " + (b.area||"") + " " + (b.station||"") + " " + (r.room||"")).toLowerCase();
    if (!hay.includes(filterText.toLowerCase())) return false;
  }
  return true;
}
function renderList(){
  const main = document.getElementById("list");
  let html = "", shown = 0;
  const ordered = [...DATA.buildings].sort((x, y) => regionRank(x.area) - regionRank(y.area));
  for (const b of ordered){
    const rs = b.rooms.filter(r => roomMatches(b, r));
    if (!rs.length) continue;
    shown += rs.length;
    html += `<section class="bldg"><h3>${b.name}</h3><div class="loc">${b.area || ""}${b.station ? " ・ " + b.station : ""}</div>`;
    for (const r of rs){
      const rej = !!rejects[r.id];
      const r2 = ratings2[r.id] || {};
      html += `<div class="room${rej ? " rejected" : ""}">
        <div class="roomtop">
          <div>
            ${r.room ? `<span class="roomname">${r.room}</span> ` : ""}<span class="facts">${r.layout || ""}${r.size ? " ・ " + r.size + "㎡" : ""}</span>
            <div class="badges">
              <span class="badge ${statusCls(r.status)}">${r.status}</span>
              ${r.change ? `<span class="badge ${badgeCls(r.change)}">${r.change}</span>` : ""}
              ${r2.s ? `<span class="badge ${rateBadgeCls(r2.s)}">駿太：${rateLabel(r2.s)}</span>` : ""}
              ${r2.m ? `<span class="badge ${rateBadgeCls(r2.m)}">万柚子：${rateLabel(r2.m)}</span>` : ""}
              ${rej ? `<span class="badge b-reject">なし</span>` : ""}
            </div>
          </div>
        </div>
        <div>${priceHTML(r)}</div>
        <div class="facts">${r.kamata_min ? "蒲田まで" + r.kamata_min : ""} ${expiryHTML(r)}</div>
        ${r.note ? `<div class="note">${r.note}</div>` : ""}
        ${r.url ? `<a class="srclink" href="${r.url}" target="_blank" rel="noopener">掲載ページを見る（${r.source || "リンク"}）</a>` : ""}
        ${r.floorplan ? `<div class="floorplan"><a href="${r.floorplan}" target="_blank" rel="noopener"><img src="${r.floorplan}" alt="間取り図" loading="lazy"></a><div class="fpcap">間取り図（タップで拡大）</div></div>` : ""}
        <div class="raterow"><span class="ratename">駿太</span><div class="ratebtns">
          <button class="ratebtn ${r2.s === "great" ? "on-great" : ""}" data-rate="${r.id}" data-person="s" data-val="great">めちゃ良い</button>
          <button class="ratebtn ${r2.s === "ok" ? "on-ok" : ""}" data-rate="${r.id}" data-person="s" data-val="ok">アリ</button>
          <button class="ratebtn ${r2.s === "notno" ? "on-notno" : ""}" data-rate="${r.id}" data-person="s" data-val="notno">ナシではない</button>
          <button class="ratebtn ${r2.s === "no" ? "on-no" : ""}" data-rate="${r.id}" data-person="s" data-val="no">ナシ</button>
        </div></div>
        <div class="raterow"><span class="ratename">万柚子</span><div class="ratebtns">
          <button class="ratebtn ${r2.m === "great" ? "on-great" : ""}" data-rate="${r.id}" data-person="m" data-val="great">めちゃ良い</button>
          <button class="ratebtn ${r2.m === "ok" ? "on-ok" : ""}" data-rate="${r.id}" data-person="m" data-val="ok">アリ</button>
          <button class="ratebtn ${r2.m === "notno" ? "on-notno" : ""}" data-rate="${r.id}" data-person="m" data-val="notno">ナシではない</button>
          <button class="ratebtn ${r2.m === "no" ? "on-no" : ""}" data-rate="${r.id}" data-person="m" data-val="no">ナシ</button>
        </div></div>
        <div class="memolist">${visibleMemos(r.id).map(e => `<div class="memoitem"><span class="memotext">${escHtml(e.t)}</span>${e.ts ? `<span class="memodate">${memoDate(e.ts)}</span>` : ""}<button class="memodel" data-memodel="${e.id}" aria-label="メモを削除">✕</button></div>`).join("")}</div>
        <div class="memopost">
          <textarea class="memoinput" data-memoinput="${r.id}" placeholder="メモを書く" rows="1"></textarea>
          <button class="memobtn" data-memopost="${r.id}">投稿</button>
        </div>
      </div>`;
    }
    html += `</section>`;
  }
  main.innerHTML = html;
  document.getElementById("empty").style.display = shown ? "none" : "block";
  main.querySelectorAll("[data-rate]").forEach(btn => btn.addEventListener("click", () => setRating(btn.dataset.rate, btn.dataset.person, btn.dataset.val)));
  main.querySelectorAll("[data-memopost]").forEach(btn => btn.addEventListener("click", () => postMemo(btn.dataset.memopost)));
  main.querySelectorAll("[data-memodel]").forEach(btn => btn.addEventListener("click", () => deleteMemo(btn.dataset.memodel)));
  renderRanking();
}

/* ===== 匿名認証（Firebase Auth REST API）。失敗時は未認証アクセスにフォールバック ===== */
const LS_ATKEY = "dousei-bukken-auth-v1";
let authCache = null;
try { authCache = JSON.parse(localStorage.getItem(LS_ATKEY) || "null"); } catch(e){ authCache = null; }
let authPromise = null;
function storeAuth(idToken, refreshToken, expiresIn){
  authCache = { idToken, refreshToken, exp: Date.now() + (parseInt(expiresIn, 10) || 3600) * 1000 };
  try { localStorage.setItem(LS_ATKEY, JSON.stringify(authCache)); } catch(e){}
}
function signUpAnon(){
  return fetch("https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + API_KEY, { method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({ returnSecureToken: true }) })
    .then(r => r.ok ? r.json() : Promise.reject(new Error("signup")))
    .then(d => storeAuth(d.idToken, d.refreshToken, d.expiresIn));
}
function getIdToken(force){
  if (!force && authCache && authCache.idToken && authCache.exp > Date.now() + 60000) return Promise.resolve(authCache.idToken);
  if (authPromise) return authPromise;
  let p;
  if (authCache && authCache.refreshToken){
    p = fetch("https://securetoken.googleapis.com/v1/token?key=" + API_KEY, { method:"POST", headers:{"Content-Type":"application/x-www-form-urlencoded"}, body: "grant_type=refresh_token&refresh_token=" + encodeURIComponent(authCache.refreshToken) })
      .then(r => r.ok ? r.json() : Promise.reject(new Error("refresh")))
      .then(d => storeAuth(d.id_token, d.refresh_token, d.expires_in))
      .catch(() => signUpAnon());
  } else {
    p = signUpAnon();
  }
  authPromise = p.then(() => { const t = authCache && authCache.idToken; authPromise = null; return t || null; })
                 .catch(() => { authPromise = null; return null; });
  return authPromise;
}
async function dbFetch(url, options, retried){
  const token = await getIdToken(false);
  const u = token ? url + "?auth=" + encodeURIComponent(token) : url;
  const res = await fetch(u, options);
  if ((res.status === 401 || res.status === 403) && token && !retried){
    await getIdToken(true);
    return dbFetch(url, options, true);
  }
  return res;
}

/* ===== ★の共有（Firebase Realtime Database の REST API） ===== */
function saveLocal(){ try { localStorage.setItem(LS_KEY, JSON.stringify(stars)); } catch(e){} }
let putTimer = null;
function schedulePut(){
  if (!STAR_URL) return;
  clearTimeout(putTimer);
  putTimer = setTimeout(() => {
    dbFetch(STAR_URL, { method:"PUT", headers:{"Content-Type":"application/json"}, body: JSON.stringify(stars) }).catch(()=>{});
  }, 500);
}
function mergeFromServer(server){
  if (!server || typeof server !== "object") return false;
  let changed = false;
  for (const k of Object.keys(server)) if (server[k] && !stars[k]){ stars[k] = true; changed = true; }
  return changed;
}
function syncFromServer(){
  if (!STAR_URL) return;
  dbFetch(STAR_URL).then(r => r.json()).then(server => {
    if (mergeFromServer(server)){ saveLocal(); renderList(); schedulePut(); }
  }).catch(()=>{});
}
function toggleStar(id){
  if (stars[id]) delete stars[id]; else stars[id] = true;
  saveLocal(); renderList(); schedulePut();
}

/* ===== 「なし」の共有（Firebase Realtime Database の REST API） ===== */
function saveLocalRejects(){ try { localStorage.setItem(LS_RKEY, JSON.stringify(rejects)); } catch(e){} }
let putRejectTimer = null;
function schedulePutRejects(){
  if (!REJECT_URL) return;
  clearTimeout(putRejectTimer);
  putRejectTimer = setTimeout(() => {
    dbFetch(REJECT_URL, { method:"PUT", headers:{"Content-Type":"application/json"}, body: JSON.stringify(rejects) }).catch(()=>{});
  }, 500);
}
function mergeRejectsFromServer(server){
  if (!server || typeof server !== "object") return false;
  let changed = false;
  for (const k of Object.keys(server)) if (server[k] && !rejects[k]){ rejects[k] = true; changed = true; }
  return changed;
}
function syncRejectsFromServer(){
  if (!REJECT_URL) return;
  dbFetch(REJECT_URL).then(r => r.json()).then(server => {
    if (mergeRejectsFromServer(server)){ saveLocalRejects(); renderList(); schedulePutRejects(); }
  }).catch(()=>{});
}
function toggleReject(id){
  if (rejects[id]) delete rejects[id]; else rejects[id] = true;
  saveLocalRejects(); renderList(); schedulePutRejects();
}

/* ===== 評価（めちゃ良い／アリ／ナシ）の共有：駿太=s、万柚子=m ===== */
function saveLocalRatings(){ try { localStorage.setItem(LS_RTKEY, JSON.stringify(ratings2)); } catch(e){} }
let putRatingsTimer = null;
function schedulePutRatings(){
  if (!RATINGS_URL) return;
  clearTimeout(putRatingsTimer);
  putRatingsTimer = setTimeout(() => {
    dbFetch(RATINGS_URL, { method:"PUT", headers:{"Content-Type":"application/json"}, body: JSON.stringify(ratings2) }).catch(()=>{});
  }, 500);
}
function syncRatingsFromServer(){
  if (!RATINGS_URL) return;
  dbFetch(RATINGS_URL).then(r => r.json()).then(server => {
    if (!server || typeof server !== "object") return;
    let changed = false;
    for (const k of Object.keys(server)){
      const sv = server[k];
      if (!sv || typeof sv !== "object") continue;
      const cur = ratings2[k] || {};
      for (const p of ["s", "m"]){
        const v = sv[p];
        if ((v === "great" || v === "ok" || v === "notno" || v === "no") && cur[p] !== v){ cur[p] = v; changed = true; }
      }
      if (cur.s || cur.m) ratings2[k] = cur;
    }
    if (changed){
      deriveStarReject();
      saveLocal(); saveLocalRejects(); saveLocalRatings(); renderList();
    }
  }).catch(()=>{});
}
function setRating(id, person, val){
  const cur = ratings2[id] || {};
  if (cur[person] === val) delete cur[person]; else cur[person] = val;
  if (cur.s || cur.m) ratings2[id] = cur; else delete ratings2[id];
  deriveStarReject();
  saveLocal(); saveLocalRejects(); saveLocalRatings();
  schedulePut(); schedulePutRejects(); schedulePutRatings();
  renderList();
}

/* ===== メモの共有（1物件に複数） ===== */
function saveLocalMemos(){ try { localStorage.setItem(LS_MKEY, JSON.stringify(memos)); } catch(e){} }
function saveLocalMemoDel(){ try { localStorage.setItem(LS_MDKEY, JSON.stringify(memoDeleted)); } catch(e){} }
let putMemosTimer = null;
function schedulePutMemos(){
  if (!MEMOS_URL) return;
  clearTimeout(putMemosTimer);
  putMemosTimer = setTimeout(() => {
    dbFetch(MEMOS_URL, { method:"PUT", headers:{"Content-Type":"application/json"}, body: JSON.stringify(memos) }).catch(()=>{});
  }, 500);
}
let putMemoDelTimer = null;
function schedulePutMemoDel(){
  if (!MEMODEL_URL) return;
  clearTimeout(putMemoDelTimer);
  putMemoDelTimer = setTimeout(() => {
    dbFetch(MEMODEL_URL, { method:"PUT", headers:{"Content-Type":"application/json"}, body: JSON.stringify(memoDeleted) }).catch(()=>{});
  }, 500);
}
function postMemo(roomId){
  const ta = document.querySelector(`[data-memoinput="${roomId}"]`);
  if (!ta) return;
  const t = ta.value.trim();
  if (!t) return;
  const entry = { id: Date.now().toString(36) + Math.random().toString(36).slice(2, 7), t, ts: Date.now() };
  if (!Array.isArray(memos[roomId])) memos[roomId] = [];
  memos[roomId].push(entry);
  saveLocalMemos(); schedulePutMemos();
  renderList();
}
function deleteMemo(entryId){
  memoDeleted[entryId] = true;
  saveLocalMemoDel(); schedulePutMemoDel();
  renderList();
}
function syncMemosFromServer(){
  if (!MEMOS_URL) return;
  dbFetch(MEMOS_URL).then(r => r.json()).then(server => {
    const sm = normalizeMemos(server);
    let changed = false;
    for (const k of Object.keys(sm)){
      const have = new Set((memos[k] || []).map(e => e.id));
      for (const e of sm[k]) if (!have.has(e.id)){ (memos[k] = memos[k] || []).push(e); changed = true; }
    }
    if (changed){
      saveLocalMemos();
      const ae = document.activeElement;
      if (!(ae && ae.classList && ae.classList.contains("memoinput"))) renderList();
    }
  }).catch(()=>{});
}
function syncMemoDelFromServer(){
  if (!MEMODEL_URL) return;
  dbFetch(MEMODEL_URL).then(r => r.json()).then(server => {
    if (!server || typeof server !== "object") return;
    let changed = false;
    for (const k of Object.keys(server)) if (server[k] && !memoDeleted[k]){ memoDeleted[k] = true; changed = true; }
    if (changed){ saveLocalMemoDel(); renderList(); }
  }).catch(()=>{});
}
document.addEventListener("visibilitychange", () => { if (!document.hidden){ syncFromServer(); syncRejectsFromServer(); syncRatingsFromServer(); syncMemosFromServer(); syncMemoDelFromServer(); } });

/* ===== フィルター ===== */
document.getElementById("statusChips").addEventListener("click", e => {
  const btn = e.target.closest("[data-status]");
  if (!btn) return;
  document.querySelectorAll("#statusChips [data-status]").forEach(c => c.classList.remove("on"));
  btn.classList.add("on");
  filterStatus = btn.dataset.status;
  renderList();
});
document.getElementById("changeChips").addEventListener("click", e => {
  const btn = e.target.closest("[data-change]");
  if (!btn) return;
  document.querySelectorAll("#changeChips [data-change]").forEach(c => c.classList.remove("on"));
  btn.classList.add("on");
  filterChange = btn.dataset.change;
  renderList();
});
document.getElementById("starChip").addEventListener("click", e => {
  filterStar = !filterStar;
  e.currentTarget.classList.toggle("on", filterStar);
  renderList();
});
document.getElementById("tokyoChip").addEventListener("click", e => {
  filterTokyo = !filterTokyo;
  e.currentTarget.classList.toggle("on", filterTokyo);
  renderList();
});
document.getElementById("rejectChip").addEventListener("click", e => {
  filterShowRejects = !filterShowRejects;
  e.currentTarget.classList.toggle("on", filterShowRejects);
  renderList();
});
document.getElementById("search").addEventListener("input", e => { filterText = e.target.value.trim(); renderList(); });

renderSummary(); renderChanges(); renderList(); syncFromServer(); syncRejectsFromServer(); syncRatingsFromServer(); syncMemosFromServer(); syncMemoDelFromServer();
</script>
</body>
</html>
"""

html = TEMPLATE.replace("__DATA_JSON__", data_js).replace("__STAR_DB_URL__", STAR_DB_URL).replace("__FIREBASE_API_KEY__", FIREBASE_API_KEY)
out = HERE / "index.html"
out.write_text(html, encoding="utf-8")
print("wrote", out, len(html), "bytes")
