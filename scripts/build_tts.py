#!/usr/bin/env python3
"""
批次產生《永無島的初次飛翔 1》Edge-TTS 語音包（zh-TW-HsiaoYuNeural，語速 -12%）。
- 來源：js/bank_mc.js、js/bank_drag.js、js/game.js（前情提要、夥伴招呼、關卡劇情、結局劇情）
- 輸出：assets/audio/<hash>.mp3 與 js/audio_map.js
- 支援增量生成（已存在的 MP3 會跳過），加 --force 可強制全部重錄，加 --prune 可清除未使用音檔。
"""

import argparse
import asyncio
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"
MAP_FILE = ROOT / "js" / "audio_map.js"

VOICE = "zh-TW-HsiaoYuNeural"
RATE = "-12%"

PUNCT_NAMES = {
    "？": "問號",
    "?": "問號",
    "！": "驚嘆號",
    "!": "驚嘆號",
    "。": "句號",
    "，": "逗號",
    ",": "逗號",
    "、": "頓號",
    "：": "冒號",
    ":": "冒號",
    "；": "分號",
    ";": "分號",
    "「": "上引號",
    "」": "下引號",
    "『": "雙引號開頭",
    "』": "雙引號結尾",
    "……": "刪節號",
    "——": "破折號",
}


def clean_for_speech(text: str) -> str:
    s = str(text or "")
    s = s.replace("{name}", "小勇士")
    s = re.sub(r"\{\}", "空格", s)
    s = re.sub(r"[（(]\s*[）)]", "括號", s)
    s = re.sub(r"_{2,}", "空格", s)
    s = re.sub(r"[✨🔊⏹🔇▶↺📊🖨📋🧭🧸]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if not s:
        return ""
    # 純標點選項轉成口語唸法（例如「？」「，　「　」」）
    if not re.search(r"[\u4e00-\u9fffA-Za-z0-9]", s):
        names = []
        i = 0
        while i < len(s):
            if s[i : i + 2] in PUNCT_NAMES:
                names.append(PUNCT_NAMES[s[i : i + 2]])
                i += 2
            elif s[i] in PUNCT_NAMES:
                names.append(PUNCT_NAMES[s[i]])
                i += 1
            else:
                i += 1
        if names:
            return "、".join(names)
    return s


def extract_texts_via_node() -> list[str]:
    node_code = r"""
const fs = require('fs');
const vm = require('vm');
const ctx = { window: {} };
vm.runInNewContext(
  fs.readFileSync('js/bank_mc.js', 'utf8') + '\n' + fs.readFileSync('js/bank_drag.js', 'utf8'),
  ctx
);
const gameSrc = fs.readFileSync('js/game.js', 'utf8').replace(/\r\n/g, '\n');
// 擷取前情提要、夥伴台詞、關卡劇情、結局劇情
const mPartners = gameSrc.match(/const PARTNERS = (\{[\s\S]*?\n\});/);
const mStages = gameSrc.match(/const STAGES = (\[[\s\S]*?\n\]);/);
const mEnding = gameSrc.match(/const ENDING = (\[[\s\S]*?\]);/);
const mPrologue = gameSrc.match(/const PROLOGUE = ('[\s\S]*?');/);
if (!mPartners || !mStages || !mEnding || !mPrologue) {
  throw new Error('Failed to parse story/dialogue constants from js/game.js');
}
const storyCtx = {};
vm.runInNewContext(
  `this.PARTNERS = ${mPartners[1]}; this.STAGES = ${mStages[1]}; this.ENDING = ${mEnding[1]}; this.PROLOGUE = ${mPrologue[1]};`,
  storyCtx
);

const texts = [];
// 共用選項前綴
['選項A', '選項B', '選項C', '選項D'].forEach(t => texts.push(t));
// 前情提要
texts.push(storyCtx.PROLOGUE);
// 夥伴招呼語
Object.values(storyCtx.PARTNERS).forEach(p => { if (p.hello) texts.push(p.hello); });
// 關卡劇情
storyCtx.STAGES.forEach(st => st.story.forEach(ln => texts.push(ln.text)));
// 結局劇情
storyCtx.ENDING.forEach(ln => texts.push(ln.text));

// 題庫（排除考注音防爆雷）
const NO_TTS = new Set(['3-Ⅰ-1', '3-Ⅰ-2', '3-Ⅰ-3']);
const all = [...ctx.window.BANK_MC, ...ctx.window.BANK_DRAG];
for (const q of all) {
  if (NO_TTS.has(q.ind) || q.noTTS) continue;
  if (q.type === 'fill' && q.text) {
    texts.push(q.q + '。句子是：' + q.text);
  } else {
    texts.push(q.q);
  }
  if (q.type === 'mc' && Array.isArray(q.opts)) {
    q.opts.forEach(o => texts.push(o));
  }
  if (q.passage) {
    texts.push(`${q.title || ''}。${q.passage}`);
  }
}
process.stdout.write(JSON.stringify(texts));
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    raw_texts = json.loads(res.stdout)
    seen = {}
    for raw in raw_texts:
        cleaned = clean_for_speech(raw)
        if cleaned and cleaned not in seen:
            seen[cleaned] = True
    return list(seen.keys())


def text_to_filename(text: str) -> str:
    h = hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode("utf-8")).hexdigest()[:12]
    return f"{h}.mp3"


async def synth_one(sem: asyncio.Semaphore, text: str, out_path: Path, retries: int = 4) -> tuple[bool, str]:
    async with sem:
        for attempt in range(1, retries + 1):
            try:
                comm = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
                await comm.save(str(out_path))
                if out_path.exists() and out_path.stat().st_size > 0:
                    return True, ""
                raise RuntimeError("Empty audio file")
            except Exception as e:
                if attempt == retries:
                    return False, f"{type(e).__name__}: {e}"
                await asyncio.sleep(1.2 * attempt)
    return False, "Unknown error"


async def main_async(args):
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    texts = extract_texts_via_node()
    print(f"共擷取 {len(texts)} 段不重複語音文字（語音：{VOICE}，語速：{RATE}）")

    mapping: dict[str, str] = {}
    todo: list[tuple[str, Path]] = []
    keep_files: set[str] = set()

    for t in texts:
        fname = text_to_filename(t)
        rel = f"assets/audio/{fname}"
        fpath = AUDIO_DIR / fname
        mapping[t] = rel
        keep_files.add(fname)
        if args.force or not fpath.exists() or fpath.stat().st_size == 0:
            todo.append((t, fpath))

    print(f"已存在跳過：{len(texts) - len(todo)}，本次需生成：{len(todo)}")

    if todo:
        sem = asyncio.Semaphore(args.concurrency)
        done = 0
        failed: list[tuple[str, str]] = []

        async def runner(t: str, p: Path):
            nonlocal done
            ok, err = await synth_one(sem, t, p)
            done += 1
            if not ok:
                failed.append((t, err))
                print(f"[失敗] ({done}/{len(todo)}) {t[:30]} -> {err}", flush=True)
            elif done % 40 == 0 or done == len(todo):
                print(f"進度：{done}/{len(todo)}", flush=True)

        await asyncio.gather(*(runner(t, p) for t, p in todo))
        if failed:
            print(f"\n共有 {len(failed)} 段生成失敗！", file=sys.stderr)
            for t, err in failed[:10]:
                print(f"  - {t[:40]}: {err}", file=sys.stderr)
            sys.exit(1)

    if args.prune:
        removed = 0
        for p in AUDIO_DIR.glob("*.mp3"):
            if p.name not in keep_files:
                p.unlink()
                removed += 1
        print(f"已清除未使用音檔：{removed} 個")

    # 輸出 js/audio_map.js
    js_content = (
        f"/* 自動產生：Edge-TTS 語音對照表（{VOICE} / {RATE}） */\n"
        f"window.AUDIO_VOICE = {json.dumps(VOICE, ensure_ascii=False)};\n"
        f"window.AUDIO_MAP = {json.dumps(mapping, ensure_ascii=False, indent=2)};\n"
    )
    MAP_FILE.write_text(js_content, encoding="utf-8")

    total_bytes = sum((AUDIO_DIR / fn).stat().st_size for fn in keep_files if (AUDIO_DIR / fn).exists())
    print(f"完成！已寫入 {MAP_FILE.relative_to(ROOT)}（共 {len(mapping)} 筆，總大小 {total_bytes / 1024 / 1024:.2f} MB）")


def main():
    parser = argparse.ArgumentParser(description="產生 Edge-TTS 靜態 MP3 語音包")
    parser.add_argument("--force", action="store_true", help="強制重新生成所有音檔")
    parser.add_argument("--prune", action="store_true", help="刪除未被對照表引用的舊 MP3")
    parser.add_argument("--concurrency", type=int, default=6, help="同時生成的連線數（預設 6）")
    args = parser.parse_args()
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
