#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""doc_consistency_check.py · 文档级机械一致性检查（打包门）v3

v2 → v3 的变化（每条都对应一次被外部审出来的真实错漏）：
  CK11 一号多义：同一编号在两处定义行里含义不同（DF4 既是检查项又是缺陷）
  CK12 未定义编号：正文引用了一个没有定义行的编号（先 WARN，两阶段部署）
  CK13 禁用词：旧记号、厂商名等「不该再出现的字符串」，清单在外部文件
  CK14 过程文档禁编号：修订记录类文件里不许出现编号——这是「滞后一轮」的病根
  CK15 第二来源：系统有 sha256sum 时用它独立复算；没有时**出声**说未执行，不静默通过

跨平台：只用标准库；取不到数判 UNKNOWN（rc=2），不判 0。
用法：
  doc_consistency_check.py <目录|文件...> [--json] [--stats]
  doc_consistency_check.py --emit-manifest <目录>
退出码：0 无 FAIL；1 有 FAIL；2 零对象/输入不可解析
"""
import os
import re
import sys
import json
import shutil
import hashlib
import difflib
import subprocess
from pathlib import Path

EMO = ['🔴', '🟡', '🟢', '⚪', '🔵']
SCOPE = ("统计口径：包内**全部文件**（含 .sh/.txt 等附件，含 MANIFEST.md 自身）；字符数 = Unicode 码点；"
         "清单表不列 MANIFEST 自身（自引用），但文件数与字数**含**它。附件也要有哈希，否则解包比对会漏。")
TERM_ROW = re.compile(r'^\| \*\*[^*]+\*\* \|')
ID_ROW = re.compile(r'^\|\s*\*{0,2}`?([A-Z]{1,3}\d{1,2})`?\*{0,2}\s*\|\s*([^|]{2,200})\|')
ID_TOK = re.compile(r'\b[A-Z]{1,3}\d{1,2}\b')
VERSION = 'v0.0'
PROCESS_DOC = ('CHANGELOG',)


SKIP_MD_DIRS = {"en", "__pycache__", ".git"}


def collect(paths):
    md, py = [], []
    for p in paths:
        pp = Path(p)
        if pp.is_dir():
            md += [str(x) for x in sorted(pp.rglob('*.md'))
                   if not (set(x.relative_to(pp).parts) & SKIP_MD_DIRS)]
            py += [str(x) for x in sorted(pp.rglob('*.py'))
                   if not (set(x.relative_to(pp).parts) & SKIP_MD_DIRS)]
        elif pp.is_file():
            (md if pp.suffix == '.md' else py if pp.suffix == '.py' else md).append(str(pp))
    return sorted(md), sorted(py)


def read(p):
    return Path(p).read_text(encoding='utf-8', errors='replace')


def all_files(dirpath):
    d = Path(dirpath)
    out = []
    for p in sorted(d.rglob('*')):
        if not p.is_file() or p.name == 'MANIFEST.md':
            continue
        if p.suffix in ('.orig', '.bak', '.tmp') or p.name.endswith('~') or '__pycache__' in str(p):
            continue
        out.append(p)
    return out


def measure(dirpath):
    fs = all_files(dirpath)
    if not fs:
        return None
    md_n = sum(1 for p in fs if p.suffix == '.md')
    return len(fs), md_n, sum(len(read(str(p))) for p in fs)


def emit_manifest(dirpath):
    d = Path(dirpath)
    rows, base = [], 0
    for p in all_files(d):
        raw = p.read_bytes()
        ch = len(raw.decode('utf-8', errors='replace'))
        rows.append((p.relative_to(d).as_posix(), len(raw), ch, hashlib.sha256(raw).hexdigest()[:16]))
        base += ch
    rows.sort()
    tp = next((p for p in d.glob('13-*.md')), None)
    terms = len([l for l in read(tp).splitlines() if TERM_ROW.match(l)]) if tp else 0
    md_n = sum(1 for r in rows if r[0].endswith('.md'))
    at_n = len(rows) - md_n
    total, body = base, ''
    for _ in range(6):
        L = ["# MANIFEST", "", f"版本：{VERSION}", "", SCOPE, "",
             f"文件数：{md_n + at_n + 1}（{md_n + 1} md + {at_n} 附件，含 MANIFEST 自身）"
             f"｜正文总字符：{total:,}｜术语表条目：{terms}", "",
             "| 文件（不含 MANIFEST 自身） | 字节 | 字符 | sha256(前16) |", "|---|---:|---:|---|"]
        for r, y, c, h in rows:
            L.append(f"| `{r}` | {y:,} | {c:,} | `{h}` |")
        body = "\n".join(L) + "\n"
        if base + len(body) == total:
            break
        total = base + len(body)
    (d / 'MANIFEST.md').write_text(body, encoding='utf-8')
    return md_n + at_n + 1, total, terms


def pipes(line):
    return re.sub(r'`[^`]*`', '', line).replace('\\|', '').count('|')


def check_file(path, legend, banned):
    text = read(path)
    lines = text.splitlines()
    base = Path(path).name
    out = []

    fence = sum(1 for l in lines if l.strip().startswith('```'))
    if fence % 2:
        out.append(('FAIL', 'CK7', 0, f'{base} 代码围栏 {fence} 个（奇数，未闭合）'))

    for m in re.finditer(r'共\s*(\d+)\s*(条|项|个|份)', text):
        seg = text[max(0, m.start() - 500): m.end() + 500]
        rng = re.findall(r'#(\d+)\s*[–\-—~]\s*#(\d+)', seg)
        if len(rng) >= 2:
            total = sum(int(b) - int(a) + 1 for a, b in rng)
            if total != int(m.group(1)):
                ln = text[:m.start()].count('\n') + 1
                out.append(('FAIL', 'CK1', ln,
                            f'{base}:{ln} 声明「共 {m.group(1)} 条」，同段区间合计 {total} 条（{rng}）'))

    for e in EMO:
        n = text.count(e)
        if n and e not in legend:
            out.append(('WARN', 'CK3', 0, f'{base} 使用 {e} ×{n}，README 图例未定义'))

    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s:\-|]+\|$', lines[i + 1].strip()):
            hc = pipes(lines[i]); j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith('|'):
                if pipes(lines[j]) != hc:
                    out.append(('WARN', 'CK6', j + 1,
                                f'{base}:{j+1} 表格列数 {pipes(lines[j])-1} ≠ 表头 {hc-1}'))
                j += 1
            nxt = None
            for m in range(j, len(lines)):
                if lines[m].startswith('##') or lines[m].startswith('---'):
                    break
                if lines[m].lstrip().startswith('|'):
                    nxt = m; break
            if nxt is not None and not (nxt + 1 < len(lines)
                                        and re.match(r'^\|[\s:\-|]+\|$', lines[nxt + 1].strip())):
                out.append(('FAIL', 'CK9', j + 1,
                            f'{base}:{j+1} 表格被空行/段落截断，第 {nxt+1} 行起表行会掉出表格'))
            i = max(j, nxt or j, i + 1)
        else:
            i += 1

    text_nc = text.replace('C4 model', '')
    grade = set(re.findall(r'([A-Z])\s*级', text_nc)) | set(re.findall(r'证据等级[：: ]*([A-Z])', text_nc))
    ids = set(re.findall(r'\b([A-Z])\d{1,2}\b', text_nc))
    both = sorted(grade & ids - {'A', 'B', 'C'})  # A/B/C 只作可靠性等级，04/09/13 同义
    if both:
        out.append(('WARN', 'CK10', 0, f'{base} 字母同时用作编号与等级：{both}'))

    for tok, why in banned:
        if tok in text:
            ln = text[:text.index(tok)].count('\n') + 1
            out.append(('FAIL', 'CK13', ln, f'{base}:{ln} 出现禁用词「{tok}」（{why}）'))

    if base.startswith(PROCESS_DOC):
        toks = sorted(set(re.findall(r'\b(?:CK|DF|AI)\d{1,2}\b', text)))
        if toks:
            out.append(('FAIL', 'CK14', 0,
                        f'{base} 是过程文档，不许出现运行编号：{toks[:8]}（用名称描述；编号会随改名过期）'))
    return out


def registry_issues(md, allow):
    defs = {}
    for p in md:
        for i, l in enumerate(read(p).splitlines(), 1):
            m = ID_ROW.match(l)
            if m:
                defs.setdefault(m.group(1), []).append((Path(p).name, i, m.group(2).strip()))
    out = []
    for tok, rows in defs.items():
        names = {r[2] for r in rows}
        if len(names) > 1 and tok not in allow:
            out.append(('FAIL', 'CK11', 0,
                        f'一号多义 {tok}：' + '；'.join(f'{a}:{b}={c[:16]}' for a, b, c in rows)))
    return out, defs


# ---------------- CK19 节级引用解析 / CK20 术语使用（第一步补完） ----------------
CN_NUM = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6,
          '七': 7, '八': 8, '九': 9, '十': 10}


def _cn2int(tok):
    tok = (tok or '').strip().replace(' ', '')
    if not tok:
        return None
    if tok.isdigit():
        return int(tok)
    if tok.startswith('十'):
        return 10 + CN_NUM.get(tok[1:], 0)
    if len(tok) == 2 and tok[1] == '十':
        return CN_NUM.get(tok[0], 0) * 10
    return CN_NUM.get(tok)


# 章引用形态：第 N 章 / NN 章 / NN 第 M 节 / NN §M / §NN（两位数=章）
CH_RE = re.compile(r'(?:第\s*(\d{1,2}|[一二三四五六七八九十]{1,3})\s*章'
                   r'|(?<![\w第§])(\d{2})\s*章'
                   r'|(?<![\w第§])(\d{2})\s*(?=第\s*\d{1,2}\s*节|§\s*\d)'
                   r'|§\s*(\d{2})(?!\d))')
SEC_RE = re.compile(r'第\s*(\d{1,2}|[一二三四五六七八九十]{1,3})\s*节|§\s*(\d{1,2})(?!\d)')


def sec_index(md):
    """章号→文件；章号→{节号: 标题}；章号→{节号: 该节正文（含标题）}"""
    ch, secs, body = {}, {}, {}
    for p in md:
        n = Path(p).name
        if not re.match(r'^\d\d-', n):
            continue
        cid = n[:2]
        ch[cid] = p
        cur, buf = None, []
        for l in read(p).splitlines():
            m = re.match(r'^##\s+(\d+)\s*[.．、]\s*(.+)$', l)
            if m:
                if cur is not None:
                    body[(cid, cur)] = '\n'.join(buf)
                cur, buf = int(m.group(1)), [m.group(2)]
                secs.setdefault(cid, {})[cur] = m.group(2).strip()
            elif l.startswith('## '):
                if cur is not None:
                    body[(cid, cur)] = '\n'.join(buf)
                cur, buf = None, []
            elif cur is not None:
                buf.append(l)
        if cur is not None:
            body[(cid, cur)] = '\n'.join(buf)
    return ch, secs, body


def ref_issues(md):
    """CK19：章/节引用必须落到真实标题；带「的+关键词」时关键词要在目标节里出现。"""
    ch, secs, body = sec_index(md)
    out = []
    n_ref = 0
    for p in md:
        name = Path(p).name
        if name == 'MANIFEST.md' or name.startswith(PROCESS_DOC):
            continue
        own = name[:2] if name[:2] in secs else None
        for i, line in enumerate(read(p).splitlines(), 1):
            mentions = [(m.end(), _cn2int(m.group(1) or m.group(2) or m.group(3) or m.group(4)))
                        for m in CH_RE.finditer(line)]
            for m in SEC_RE.finditer(line):
                n_ref += 1
                sec = _cn2int(m.group(1) or m.group(2))
                prev = [c for end, c in mentions if end <= m.start()]
                if not prev and own is None:
                    out.append(('WARN', 'CK19', i,
                                f'{name}:{i} 节引用「{m.group(0)}」无归属章节，无法解析（写明「NN 章第 M 节」）'))
                    continue
                cid = f'{prev[-1]:02d}' if prev else own
                if cid not in secs:
                    out.append(('FAIL', 'CK19', i, f'{name}:{i} 引用章 {cid}，包内无该章文件'))
                    continue
                if sec not in secs[cid]:
                    out.append(('FAIL', 'CK19', i,
                                f'{name}:{i} 引用「{m.group(0)}」→ {cid} 章只有节 {sorted(secs[cid])}'))
                    continue
                tail = line[m.end():m.end() + 18]
                km = re.match(r'\s*的\s*([\u4e00-\u9fa5A-Za-z]{2,10})', tail)
                if km:
                    kw = km.group(1)
                    target = body.get((cid, sec), '')
                    if kw not in target and not any(kw[j:j + 3] in target for j in range(len(kw) - 2)):
                        out.append(('WARN', 'CK19', i,
                                    f'{name}:{i} 引用 {cid}-{sec}「{secs[cid][sec]}」，其后关键词「{kw}」在该节里找不到（疑似指错节）'))
    out.append(('INFO', 'CK19', 0, f'解析节级引用 {n_ref} 条（0 条解析=判据瞎了，不是通过）'))
    return out


TERM_DEF = re.compile(r'^\|\s*\*\*(.+?)\*\*\s*\|\s*([^|]{2,})\|\s*([^|]*)\|')
# 自造词候选：加粗短语里排除「强调句」——含虚词/否定/操作词的一律不算术语
STOP_WORDS = ('的', '了', '不', '没', '别', '把', '被', '会', '要', '需', '才', '就', '都', '也',
              '只', '先', '再', '若', '如果', '即', '和', '与', '或', '各类', '必须', '只有',
              '不是', '就是', '而', '则', '其', '这', '那', '每', '各', '自己', '才算', '说成')
NOUN_SUFFIX = ('门禁', '闸', '表', '层', '态', '实验', '验证', '复现', '裁定', '处置',
               '清单', '账', '制', '税', '法', '族', '门', '率', '数', '卡', '链',
               '档', '器', '库', '矩阵', '纪律', '三态', '公式', '模块', '台账', '窗口')


def term_index(md):
    """只收「| 术语 | 一句话定义 | 出处 |」表的行；结构记号表（记号/含义）只作阅读辅助，不要求正文用到。"""
    tp = next((p for p in md if Path(p).name.startswith('13-')), None)
    if not tp:
        return {}, None
    terms = {}
    in_term = False
    for l in read(tp).splitlines():
        if l.lstrip().startswith('|'):
            cells = [c.strip() for c in l.strip().strip('|').split('|')]
            if cells and cells[0] == '术语':
                in_term = True
                continue
            if cells and cells[0] in ('记号', '编号', '族'):
                in_term = False
        elif l.strip():
            in_term = False
        if not in_term:
            continue
        m = TERM_DEF.match(l)
        if m:
            src = m.group(3).strip()
            aliases = re.findall(r'别名[:：]\s*([^）)]+)', src)
            terms[m.group(1).strip()] = {'def': m.group(2).strip(), 'src': src,
                                         'alias': [a.strip() for a in aliases if a.strip()]}
    return terms, tp


def term_variants(name):
    """术语的正文写法变体：去空格、破折号归一、「A / B」拆开、「X（内）Y」→ X内Y / 内YX。"""
    base = name.replace(' ', '').replace('–', '-').replace('—', '-')
    out = {base}
    for part in re.split(r'[/、]', base):
        part = part.strip()
        if part:
            out.add(part)
    m = re.match(r'^(.+?)[（(](.+?)[）)]$', base)
    if m:
        pre, inner = m.group(1), m.group(2)
        out |= {pre + inner, inner + pre, pre}
    return {v for v in out if len(v) >= 2}


def _canon(text):
    return text.replace(' ', '').replace('–', '-').replace('—', '-')


def term_issues(md):
    """CK20：
    A1 FAIL 术语表登记的术语在正文一次都没出现（幻影定义；按变体匹配，破折号/斜杠/括号不算不同写法）
    A2 WARN 术语在表里「出处」章里找不到（出处过期）
    B  FAIL 正文加粗自造词 ≥2 次出现但 13 章无定义（单次加粗算修辞，不判；豁免表 tools/term_allow.txt，注释可审计）
    """
    terms, tp = term_index(md)
    if not terms:
        return [('WARN', 'CK20', 0, '包内没有 13 章术语表，术语判据无法执行（不是通过）')]
    body_docs = [p for p in md if Path(p).name != 'MANIFEST.md'
                 and not Path(p).name.startswith(PROCESS_DOC)
                 and p != tp]
    raw = {Path(p).name: read(p) for p in body_docs}
    txt = {n: _canon(t) for n, t in raw.items()}
    out = []
    for name, meta in sorted(terms.items()):
        variants = term_variants(name)
        for a in meta.get('alias', []):
            variants |= term_variants(a)
        hits = [n for n, t in txt.items() if any(v in t for v in variants)]
        if not hits:
            out.append(('FAIL', 'CK20', 0,
                        f'术语「{name}」在正文一次都没出现（幻影定义：删掉，或把正文改成这个写法）'))
            continue
        src = re.findall(r'\d{2}', meta['src'])
        if src and not any(n[:2] in src for n in hits):
            out.append(('WARN', 'CK20', 0,
                        f'术语「{name}」表里出处 {meta["src"]}，正文出现在 {sorted(n[:2] for n in hits)}'))
    allow = set()
    ap = Path(tp).parent / 'tools' / 'term_allow.txt'
    if ap.exists():
        allow = {l.split('#')[0].strip() for l in read(str(ap)).splitlines()
                 if l.split('#')[0].strip()}
    cand = {}
    aliases = {a for m in terms.values() for a in m.get('alias', [])}
    for n, t in raw.items():
        for m in re.finditer(r'\*\*(.+?)\*\*', t):
            s = m.group(1).strip().rstrip('。：:')
            if not (2 <= len(s) <= 12) or re.search(r'[，。、；：！？…（）()「」“”"\'·:;,.!?+/≠]', s):
                continue
            if any(w in s for w in STOP_WORDS) or s in allow:
                continue
            if not s.endswith(NOUN_SUFFIX) or s in terms or s in aliases:
                continue
            cand[s] = cand.get(s, 0) + 1
    for s, n in sorted(cand.items(), key=lambda kv: -kv[1]):
        if n >= 2:
            out.append(('FAIL', 'CK20', 0,
                        f'自造词「{s}」正文出现 {n} 次但 13 章无定义（要么补一条，要么进 term_allow.txt 并写明为什么是修辞）'))
    return out


ID_RE = re.compile(r'\b([A-Z]{1,2})(\d{1,2})([a-z]?)\b')
ID_SKIP = {'Q1', 'Q2', 'Q3', 'Q4', 'H1', 'H2', 'P0', 'P1', 'P2', 'P3', 'S1', 'S2'}
SEC_LEAK = (r'/home/[A-Za-z0-9._-]+/', r'/Users/[A-Za-z0-9._-]+/',
            r'\b192\.168\.\d{1,3}\.\d{1,3}\b', r'\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
            r'[A-Z]:\\Users')


def _added_lines(root, base):
    """行级差分：base 里有→difflib 比对取新增/替换行；base 里没有→整文件算新增。"""
    root, base = Path(root), Path(base)
    out = []
    for p in sorted(root.rglob('*')):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if rel.parts and rel.parts[0] in ('__pycache__', '.git'):
            continue
        try:
            new = p.read_text(encoding='utf-8').splitlines()
        except UnicodeDecodeError:
            continue
        op = base / rel
        old = op.read_text(encoding='utf-8').splitlines() if op.exists() else []
        sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
        for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
            if tag in ('insert', 'replace'):
                out.extend((str(rel), k + 1, new[k]) for k in range(j1, j2))
    return out


def _added_lines_git(root, rev):
    """git diff 口径：解析 -U0 补丁的 +c,d 段，只取新增行。"""
    root = Path(root)
    out = []
    names = subprocess.run(['git', '-C', str(root), '-c', 'core.quotepath=false',
                            'diff', '--name-only', '-z', rev],
                           capture_output=True, text=True, check=True).stdout.split('\0')
    for rel in [n for n in names if n]:
        p = root / rel
        if not p.exists() or p.suffix not in ('.md', '.py', '.sh', '.txt'):
            continue
        patch = subprocess.run(['git', '-C', str(root), 'diff', '-U0', rev, '--', rel],
                               capture_output=True, text=True, check=True).stdout
        lines = p.read_text(encoding='utf-8').splitlines()
        for m in re.finditer(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@', patch, re.M):
            start, cnt = int(m.group(1)), int(m.group(2) or 1)
            for k in range(start, start + cnt):
                if 0 < k <= len(lines):
                    out.append((rel, k, lines[k - 1]))
    return out


def _gen_module(root):
    """加载包内 tools/gen_tables.py——与生成器共用同一份渲染逻辑，避免两处实现漂移。"""
    import importlib.util
    p = root / 'tools' / 'gen_tables.py'
    if not p.is_file():
        return None
    spec = importlib.util.spec_from_file_location('_pkg_gen_tables', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _gen_block(text, name):
    i = text.find(f'<!-- gen:{name}:begin')
    if i < 0:
        return None
    j = text.find(f'<!-- gen:{name}:end -->', i)
    return None if j < 0 else text[i:j]


FAM_RANGE_RE = re.compile(r'([A-Z]{1,3})(\d{1,2})\s*[–-]\s*(?:([A-Z]{1,3}))?(\d{1,2})')


def fam_member_issues(root):
    """CK22：族表声明的区间展开后，必须等于定义处文件里实测的成员集合。

    与 CK21 的分工：CK21 问「表是不是生成器当前的输出」，CK22 问「表说的成员
    正文里是否真有、有没有多」——区间写法会把空洞藏起来（D1–D9 盖住缺 D8），
    所以必须独立展开核对，不能只信生成器。
    """
    out = []
    famp = root / 'tools' / 'family_registry.json'
    doc = root / '13-术语表.md'
    if not famp.is_file() or not doc.is_file():
        out.append(('WARN', 'CK22', 0,
                    '缺 tools/family_registry.json 或 13 章：族区间无法核对（不是通过）'))
        return out
    try:
        spec = json.loads(famp.read_text(encoding='utf-8'))
    except json.JSONDecodeError as e:
        out.append(('FAIL', 'CK22', 0, f'tools/family_registry.json 不是合法 JSON：{e}'))
        return out
    block = _gen_block(doc.read_text(encoding='utf-8'), 'families')
    if block is None:
        out.append(('FAIL', 'CK22', 0, '13 章编号族表不是生成块（找不到 gen:families 标记）'))
        return out

    declared = {}
    for line in block.splitlines():
        if not line.startswith('| ') or line.startswith('| 族'):
            continue
        cell = line.split('|')[1]
        for m in FAM_RANGE_RE.finditer(cell):
            declared.setdefault(m.group(1), set()).update(
                range(int(m.group(2)), int(m.group(4)) + 1))

    mod = _gen_module(root)
    if mod is None:
        out.append(('WARN', 'CK22', 0, '包内无 tools/gen_tables.py：族成员无法实测（不是通过）'))
        return out

    # 哪些族「有成员正则可实测」以 registry.yaml 为准（不再看老 members 字段）；
    # 这里独立展开登记区间、独立实测正文，不复用生成器那句「一致」。
    reg = mod._load_registry_yaml(root)
    measured = [(k, w, df_, pat) for k, w, df_, pat, _sc in reg['ranges']
                if pat.strip() not in ('', '--') and k != 'CK']
    fam_measured = {k for k, *_ in measured}
    prose = [row['fam'] for row in spec['rows'] if row['fam'] not in fam_measured]
    for fam, want, def_file, pat in measured:
        try:
            got_by_pre = mod._measure(root, def_file, pat)
            exp_by_pre = mod._expand(want)
        except mod.GenError as e:
            out.append(('FAIL', 'CK22', 0, f'族 {fam} 成员实测失败：{e}'))
            continue
        if got_by_pre != exp_by_pre:
            details = []
            for pre in sorted(set(got_by_pre) | set(exp_by_pre)):
                g, e_ = got_by_pre.get(pre, set()), exp_by_pre.get(pre, set())
                if g != e_:
                    details.append(f'{pre}：登记多 {sorted(e_ - g)[:6] or "无"} / '
                                   f'登记缺 {sorted(g - e_)[:6] or "无"}')
            out.append(('FAIL', 'CK22', 0,
                        f'族 {fam} 区间与正文实测不符（{def_file}）：' + '；'.join(details)))
    if prose:
        out.append(('INFO', 'CK22', 0,
                    f'散文/图内定义族 {len(prose)} 个未机械核对（不假绿）：{"、".join(prose)}'))
    return out


def gen_issues(md):
    """CK21：三张生成表必须等于生成器重算结果——手改表/新增文件不登记，都在这红。"""
    root = Path(md[0]).parent
    out = []
    mod = _gen_module(root)
    if mod is None:
        out.append(('WARN', 'CK21', 0,
                    '包内无 tools/gen_tables.py：目录/检查项/编号族表无法重算（不是通过）'))
    else:
        try:
            res = mod.compare(root)
        except Exception as e:                     # noqa: BLE001 生成器异常必须出声
            out.append(('FAIL', 'CK21', 0, f'生成器重算抛错：{e!r}'))
            res = []
        for ok, doc_name, block_name, msg in res:
            if not ok:
                out.append(('FAIL', 'CK21', 0,
                            f'{doc_name} 的 {block_name} 表与生成器重算不一致 —— {msg}'
                            f'（改源后重跑 tools/gen_tables.py）'))
        if res and all(r[0] for r in res):
            out.append(('INFO', 'CK21', 0,
                        f'生成表 {len(res)} 块与源一致（重跑 tools/gen_tables.py 无差异）'))
    out += fam_member_issues(root)
    return out


def diff_issues(root, added, banned, legend_ids, fams_reg):
    """差分门：只对新增行跑严规则，全量门保持不动。返回 (issues, 新增行数)。"""
    root = Path(root)
    md, _py = collect([str(root)])
    ch, secs, body = sec_index(md)
    terms, tp = term_index(md)
    aliases = {a for m in terms.values() for a in m.get('alias', [])}
    allow = set()
    ap = root / 'tools' / 'term_allow.txt'
    if ap.exists():
        allow = {l.split('#')[0].strip() for l in read(str(ap)).splitlines() if l.split('#')[0].strip()}
    out, n_add = [], 0
    for rel, ln, line in added:
        where = f'{rel}:{ln}'
        if Path(rel).name == 'MANIFEST.md' or line.lstrip().startswith('<!--'):
            continue
        n_add += 1
        for tok, why in banned:
            if tok and tok in line:
                out.append(('FAIL', 'S5', ln, f'{where} 新增行含禁用词「{tok}」（{why}）'))
        for v in re.findall(r'\bv\d+\.\d+(?:[a-z])?\b', line):
            if v != VERSION:
                out.append(('FAIL', 'S6', ln, f'{where} 新增行版本号 {v} ≠ 统一版本 {VERSION}'))
        for pat in SEC_LEAK:
            if re.search(pat, line):
                out.append(('FAIL', 'S7', ln, f'{where} 新增行含内部路径/内网地址（外发件不可用）'))
                break
        for m in ID_RE.finditer(line):
            tok = m.group(0)
            if tok in ID_SKIP or tok in legend_ids:
                continue
            fam, num = m.group(1), int(m.group(2))
            if fam in fams_reg and num <= 30:
                continue          # 已登记族的编号段（J1–J3 之类）
            if tok not in legend_ids:
                out.append(('FAIL', 'S1', ln, f'{where} 新增编号 {tok} 未在 13 章登记'))
        mentions = [(m.end(), _cn2int(m.group(1) or m.group(2) or m.group(3) or m.group(4)))
                    for m in CH_RE.finditer(line)]
        name = Path(rel).name
        own = name[:2] if name[:2] in secs else None
        for m in SEC_RE.finditer(line):
            sec = _cn2int(m.group(1) or m.group(2))
            prev = [c for e, c in mentions if e <= m.start()]
            if not prev and own is None:
                out.append(('WARN', 'S8', ln, f'{where} 新增节引用「{m.group(0)}」无归属章节，解析不了'))
                continue
            cid = f'{prev[-1]:02d}' if prev else own
            if cid not in secs or sec not in secs[cid]:
                out.append(('FAIL', 'S2', ln,
                            f'{where} 新增引用「{m.group(0)}」落不到真实标题（{cid} 章节 {sorted(secs.get(cid, []))}）'))
        for m in re.finditer(r'\*\*(.+?)\*\*', line):
            s = m.group(1).strip().rstrip('。：:')
            if Path(rel).name.startswith('13-') or re.match(r'^\s*\|\s*\*\*', line):
                continue      # 13 章就是定义处；表格行里的加粗是词条名
            if not (2 <= len(s) <= 12) or re.search(r'[，。、；：！？…（）()「」“”"\'·:;,.!?+/≠]', s):
                continue
            if any(w in s for w in STOP_WORDS) or s in allow or s in terms or s in aliases:
                continue
            if s.endswith(NOUN_SUFFIX):
                out.append(('WARN', 'S3', ln, f'{where} 新增行引入加粗自造词「{s}」，13 章无定义'))
        if line.lstrip().startswith('|'):
            continue      # 表格里的数字多编号/出处列，S4 不在表格上判
        for m in re.finditer(r'(?<![#\d/])\b\d{2,}\b(?!\s*(年|月|日|条|章|节|%|px|KB|MB|GB))', line):
            seg = line[max(0, m.start() - 120): m.end() + 120]
            if not re.search(r'(口径|实测|估算|约|上限|非账单|来源|按|据|共|其中|条|个|份|次|行|字|K)', seg):
                out.append(('WARN', 'S4', ln, f'{where} 新增行数字 {m.group(0)} 无口径'))
                break
    return out, n_add



# ---------------------------------------------------------------- CK23–CK26

def _expand_ranges(text):
    """「S1–S5」「D1–D8、I1–I11」→ {前缀: {编号}}。"""
    got = {}
    for seg in text.split('、'):
        seg = seg.strip()
        m = re.fullmatch(r'([A-Z]{1,2})(\d+)\s*[–—~-]\s*([A-Z]{1,2})?(\d+)', seg)
        if m:
            pre, a = m.group(1), int(m.group(2))
            pre2, b = m.group(3) or pre, int(m.group(4))
            if pre2 == pre:
                got.setdefault(pre, set()).update(range(a, b + 1))
            elif ord(pre2) > ord(pre):
                for code in range(ord(pre), ord(pre2) + 1):
                    got.setdefault(chr(code), set()).update(range(a, b + 1))
            continue
        m = re.fullmatch(r'([A-Z]{1,2})(\d+)', seg)
        if m:
            got.setdefault(m.group(1), set()).add(int(m.group(2)))
    return got


def _declared_families(root):
    """读 registry.yaml 的 ranges 段，返回 {前缀: {编号}}。"""
    regp = root / 'tools' / 'registry.yaml'
    if not regp.exists():
        return None
    declared, inr = {}, False
    for line in read(str(regp)).splitlines():
        if line.strip() == 'ranges:':
            inr = True
            continue
        if line.startswith('chapters:'):
            inr = False
        if not inr or not line.strip().startswith('- '):
            continue
        parts = [x.strip() for x in line.strip()[2:].split('|')]
        if len(parts) != 5:
            continue
        for pre, ids in _expand_ranges(parts[1]).items():
            declared.setdefault(pre, set()).update(ids)
    return declared


def outside_id_issues(root, md):
    """CK23：全包扫「字母+数字」，不属于任何已登记族的一律 FAIL。"""
    out = []
    declared = _declared_families(root)
    if declared is None:
        return [('WARN', 'CK23', 0, '包内无 tools/registry.yaml：表外编号无法判定（不是通过）')]
    allowp = root / 'tools' / 'allow_id_tokens.txt'
    allow = set()
    if allowp.exists():
        allow = {l.split('\t')[0].strip() for l in read(str(allowp)).splitlines()
                 if l.strip() and not l.startswith('#')}
    unknown = {}
    for p_ in md:
        for m in re.finditer(r'(?<![A-Za-z0-9])([A-Z]{1,2})(\d{1,3})(?!\d)', read(p_)):
            tok, pre, num = m.group(0), m.group(1), int(m.group(2))
            if tok in allow or (pre in declared and num in declared[pre]):
                continue
            unknown.setdefault(tok, set()).add(Path(p_).name)
    if unknown:
        detail = '；'.join(f'{k}({",".join(sorted(v))})' for k, v in sorted(unknown.items())[:10])
        out.append(('FAIL', 'CK23', 0,
                    f'表外编号 {len(unknown)} 个：既没在任何族登记，也不在白名单 —— {detail}'))
    else:
        out.append(('INFO', 'CK23', 0,
                    f'表外编号 0 个（已登记 {len(declared)} 组前缀，白名单 {len(allow)} 条）'))
    return out


def tool_help_issues(root):
    """CK24：包内每个 tools/*.py 必须 --help 可跑且给出用法（失败还回 0 的算假绿）。"""
    out = []
    tdir = root / 'tools'
    if not tdir.is_dir():
        return [('WARN', 'CK24', 0, '包内无 tools/ 目录（不是通过）')]
    bad, ok = [], 0
    for f in sorted(tdir.glob('*.py')):
        try:
            r = subprocess.run([sys.executable, str(f), '--help'], capture_output=True,
                               text=True, timeout=20, cwd=str(root))
        except Exception as e:
            bad.append(f'{f.name} 跑不起来（{e.__class__.__name__}）')
            continue
        txt = (r.stdout or '') + (r.stderr or '')
        if r.returncode != 0:
            bad.append(f'{f.name} --help rc={r.returncode}')
        elif '用法' not in txt and 'usage' not in txt.lower():
            bad.append(f'{f.name} --help 没有用法说明')
        else:
            ok += 1
    if bad:
        out.append(('FAIL', 'CK24', 0, f'工具自述不全 {len(bad)} 个：' + '；'.join(bad)))
    else:
        out.append(('INFO', 'CK24', 0, f'{ok} 个工具 --help 均可用'))
    return out


def term_source_issues(md):
    """CK25：术语表的「出处」列必须指向真的出现该术语的文件。"""
    out = []
    tp = next((x for x in md if Path(x).name.startswith('13-')), None)
    if not tp:
        return [('WARN', 'CK25', 0, '找不到 13 章（不是通过）')]
    root = Path(tp).parent
    chap = {}
    for x in md:
        m = re.match(r'(\d{2})-', Path(x).name)
        if m:
            chap[m.group(1)] = read(x)
    bad, n = [], 0
    for line in read(tp).splitlines():
        if not TERM_ROW.match(line) or line.count('|') < 4:
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        term = re.sub(r'\*\*', '', cells[0]).strip()
        src = cells[-1]
        nums = re.findall(r'\b(\d{2})\b', src)
        n += 1
        variants = [re.sub(r'（[^）]*）|\([^)]*\)', '', v).strip()
                    for v in re.split(r'[、/／]', term)]
        variants = [v for v in variants if len(v) >= 2] or [term]
        hit = [x for x in nums if x in chap
               and any(v in chap[x] for v in variants)]
        if nums and not hit:
            bad.append(f'{term}→出处「{src}」里找不到该词')
    if bad:
        out.append(('FAIL', 'CK25', 0, f'术语出处对不上 {len(bad)} 条：' + '；'.join(bad[:8])))
    elif n:
        out.append(('INFO', 'CK25', 0, f'术语出处解析通过 {n} 条'))
    return out


def template_family_issues(root, md):
    """CK26：assets 模板里出现的编号，必须属于该模板声明的族。"""
    out = []
    adir = root / 'assets'
    if not adir.is_dir():
        return [('INFO', 'CK26', 0, '包内无 assets/：无模板可查')]
    declared = _declared_families(root) or {}
    bad, n = [], 0
    for f in sorted(adir.glob('*.md')):
        t = read(str(f))
        m = re.search(r'引用编号族[：:]\s*(.+)', t)
        allow = set(re.findall(r'[A-Z]{1,2}', m.group(1))) if m else set()
        n += 1
        for mm in re.finditer(r'(?<![A-Za-z0-9])([A-Z]{1,2})(\d{1,3})(?!\d)', t):
            pre = mm.group(1)
            if pre in allow:
                continue
            bad.append(f'{f.name}:{mm.group(0)}（属 {pre} 族，未在「引用编号族」声明）')
    if bad:
        out.append(('FAIL', 'CK26', 0, f'模板编号越族 {len(bad)} 处：' + '；'.join(bad[:8])))
    elif n:
        out.append(('INFO', 'CK26', 0, f'{n} 个模板的编号族与声明一致'))
    return out



def _posix(p):
    """清单键与外部工具参数共用同一个归一函数：一律 POSIX 斜杠。"""
    return Path(p).as_posix()


def hash_from_output(out):
    """从 sha256sum/shasum/certutil 的输出里取 64 位 hex。

    Git 版工具在 Windows 上会给含反斜杠的路径加转义前缀（反斜杠 + hash + 空格 + path），
    所以先剥掉前导反斜杠再匹配——否则「有哈希却认不出」会被误判成不一致。
    """
    for tok in out.replace(':', ' ').split():
        tok = tok.lstrip(chr(92))
        if re.fullmatch(r'[0-9a-fA-F]{64}', tok):
            return tok[:16]
    return None


def ext_hash(fp):
    """调系统校验工具取哈希；传 POSIX 路径（Windows 上 str(Path) 是反斜杠）。"""
    target = _posix(fp)
    for tool, args in (('sha256sum', [target]),
                       ('shasum', ['-a', '256', target]),
                       ('certutil', ['-hashfile', target, 'SHA256'])):
        exe = shutil.which(tool)
        if not exe:
            continue
        out = subprocess.run([exe] + args, capture_output=True, text=True).stdout
        return hash_from_output(out), tool
    return None, None



def _section_bounds(lines, num):
    """按小节号取行区间；num='开头' 表示文件开头到第一个 ## 标题。"""
    if num == '开头':
        for i, l in enumerate(lines):
            if re.match(r'^##\s+\S', l):
                return 0, i
        return 0, len(lines)
    for i, l in enumerate(lines):
        m = re.match(r'^#{2,4}\s*([\d.]+)', l)
        if not m:
            continue
        got = m.group(1).rstrip('.')
        if got == num or got.startswith(num + '.'):
            j = len(lines)
            for k in range(i + 1, len(lines)):
                if re.match(r'^#{1,4}\s+\S', lines[k]) and \
                        not re.match(r'^#{2,4}\s*' + re.escape(num), lines[k]):
                    j = k
                    break
            return i, j
    return None


CUE_WORDS = ('是', '指', '表示', '记作', '定义为', '含义', '分为', '：')


def check_defsite(root):
    """CK29：登记表写的「NN 章 §N」那一节里，必须真有该族成员的定义行。

    与 CK22 分工：CK22 只问「定义处文件里成员集合对不对」，不问「是不是那一节」；
    定义处指错小节时 CK22 照过。这里按字符串回验：解析 → 定位小节 → 用族成员
    正则找定义行（表格行需 ≥8 个非 ASCII 字符，散文行需含定义提示词）。
    """
    out = []
    root = Path(root)
    frp = root / 'tools' / 'family_registry.json'
    reg = root / 'tools' / 'registry.yaml'
    if not frp.is_file() or not reg.is_file():
        out.append(('WARN', 'CK29', 0, '缺 family_registry.json 或 registry.yaml，定义处无法回验（不是通过）'))
        return out
    rows = json.loads(frp.read_text(encoding='utf-8')).get('rows', [])
    pat = {}
    for line in reg.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^\s*-\s+([^|]+)\|([^|]*)\|([^|]*)\|([^|]*)\|', line)
        if not m:
            continue
        fam, _rng, _f, rx = (x.strip() for x in m.groups())
        pat[fam] = None if rx in ('--', '') else rx
    for row in rows:
        fam, where = row.get('fam'), (row.get('where') or '').strip()
        if not fam or not where:
            continue
        rx = pat.get(fam)
        head = where.split('（')[0]
        mc = re.search(r'(\d{2})\s*章', head)
        if not mc:
            continue
        chap = mc.group(1)
        ms = re.search(r'§\s*([\d.]+)', head)
        sec = ms.group(1).rstrip('.') if ms else ('开头' if '开头' in head else '*')
        fp = next((p for p in sorted(root.glob(chap + '-*.md'))), None)
        if fp is None:
            out.append(('FAIL', 'CK29', 0, f'族 {fam} 的定义处 {where} 指向的 {chap} 章文件不存在'))
            continue
        lines = fp.read_text(encoding='utf-8').splitlines()
        b = (0, len(lines)) if sec == '*' else _section_bounds(lines, sec)
        if b is None:
            out.append(('FAIL', 'CK29', 0, f'族 {fam} 的定义处写成 {where}，但 {fp.name} 里找不到 §{sec} 这一节'))
            continue
        body = lines[b[0]:b[1]]
        if rx is None:      # 散文族：靠族名里的字母 + 定义提示词判断
            letters = [x for x in re.findall(r'[A-Z]{1,2}', fam) if x.isalpha()]
            if fam.startswith('TBD'):
                continue
            good = []
            for ln in body:
                hit = sum(1 for x in dict.fromkeys(letters) if x in ln)
                if hit >= max(1, len(dict.fromkeys(letters)) - 1) and any(w in ln for w in CUE_WORDS):
                    good.append(ln)
            if not good:
                out.append(('FAIL', 'CK29', 0,
                            f'族 {fam} 的定义处写 {where}，但该节只说名称、没有定义句（疑似指错小节）'))
            continue
        defs = []
        for ln in body:
            if not re.search(rx, ln):
                continue
            if ln.lstrip().startswith('|'):
                if len(re.findall(r'[^\x00-\x7f]', ln)) >= 8:
                    defs.append(ln)
            elif any(w in ln for w in CUE_WORDS):
                defs.append(ln)
            elif re.search(r'\[[^\]]{2,}\]', ln) and len(re.findall(r'[^\x00-\x7f]', ln)) >= 8:
                defs.append(ln)          # mermaid 节点标签也算定义行
        if not defs:
            out.append(('FAIL', 'CK29', 0,
                        f'族 {fam} 的定义处写 {where}，但该节里没有成员定义行（该节可能只是列举或别的表）'))
    return out



def check_registry_selfref(root):
    """CK30：定义处不得指向登记表所在小节——那等于让被验对象给自己作证。"""
    out = []
    root = Path(root)
    terms = next((p for p in root.glob('13-*.md')), None)
    if terms is None:
        return [('WARN', 'CK30', 0, '找不到 13 章术语表，登记表自指检查未执行（不是通过）')]
    lines = terms.read_text(encoding='utf-8').splitlines()
    blocks = []
    for tag in ('gen:checks', 'gen:families'):
        b0 = b1 = None
        for i, ln in enumerate(lines):
            if tag + ':begin' in ln:
                b0 = i
            if tag + ':end' in ln:
                b1 = i
                break
        if b0 is not None and b1 is not None:
            blocks.append((b0, b1))
    if not blocks:
        return [('WARN', 'CK30', 0, '登记表块（gen:checks / gen:families）边界未找到，自指检查未执行（不是通过）')]
    frp = root / 'tools' / 'family_registry.json'
    if not frp.is_file():
        return out
    rows = json.loads(frp.read_text(encoding='utf-8')).get('rows', [])
    for row in rows:
        fam, where = row.get('fam'), (row.get('where') or '').strip()
        head = where.split('（')[0].split('、')[0]
        if not fam or '13' not in head:
            continue
        mc = re.search(r'13\s*章', head)
        if not mc:
            continue
        ms = re.search(r'§\s*([\d.]+)', head)
        sec = ms.group(1).rstrip('.') if ms else None
        hit = False
        if sec:
            b = _section_bounds(lines, sec)
            for b0, b1 in blocks:
                if (b and not (b[1] <= b0 or b[0] >= b1)) or (b is None and b0 <= len(lines)):
                    hit = True                          # 与登记表块相交，或该节根本不存在
        else:
            hit = True                                  # 指整章 → 必然覆盖登记表
        if hit:
            out.append(('FAIL', 'CK30', 0,
                        f'族 {fam} 的定义处写成 {where}，指向的是登记表所在小节（自证循环），'
                        f'必须指真正定义该族的那一节'))
    return out


def main(argv):
    args, skip_next = [], False
    for a in argv[1:]:
        if skip_next:
            skip_next = False
            continue
        if a in ('--diff-base', '--diff-git'):
            skip_next = True
            continue
        args.append(a)
    args = [a for a in args if not a.startswith('--')]
    as_json = '--json' in argv

    global VERSION
    probe_dir = Path(args[0]) if args else Path('.')
    for cand in sorted(probe_dir.rglob('10-*.md')) if probe_dir.is_dir() else [probe_dir]:
        m = re.search(r'版本：(v\d+\.\d+(?:[a-z])?)', read(str(cand)))
        if m:
            VERSION = m.group(1)
            break

    if '--emit-manifest' in argv:
        n, ch, tm = emit_manifest(args[0] if args else '.')
        print(f'MANIFEST 已生成：files={n} chars={ch:,} terms={tm}')
        return 0

    md, py = collect(args if args else ['.'])
    if not md and not py:
        print('UNKNOWN: 零对象（目录里没有 .md/.py）', file=sys.stderr)
        return 2

    if '--verify' in argv:
        a, b = args[0], args[1]
        def tree(d):
            root = Path(d)
            return {x.relative_to(root).as_posix(): hashlib.sha256(x.read_bytes()).hexdigest()
                    for x in all_files(d)}
        ta, tb = tree(a), tree(b)
        diff = [k for k in set(ta) | set(tb) if ta.get(k) != tb.get(k)]
        print(f'verified={len(ta)} diff={len(diff)}' + (f' -> {diff[:5]}' if diff else ''))
        return 1 if diff else 0

    if '--stats' in argv:
        tp = next((p for p in md if Path(p).name.startswith('13-')), None)
        tm = len([l for l in read(tp).splitlines() if TERM_ROW.match(l)]) if tp else 0
        print(f'files={len(md)+len(py)} md={len(md)} py={len(py)} '
              f'chars={sum(len(read(p)) for p in md+py):,} terms={tm}')
        return 0

    for p in md:
        if Path(p).name.startswith('10-'):
            m = re.search(r'版本：(v\d+\.\d+(?:[a-z])?)', read(p))
            if m:
                VERSION = m.group(1)
                break

    root = Path(md[0]).parent if md else Path('.')
    banned, allow = [], set()
    bp, ap = root / 'tools' / 'banned_tokens.txt', root / 'tools' / 'allow_same_family.txt'
    if bp.exists():
        for l in read(bp).splitlines():
            if l.strip() and not l.startswith('#'):
                l = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), l)
                parts = l.split('\t') if '\t' in l else l.split('|', 1)
                banned.append((parts[0].strip(), parts[1].strip() if len(parts) > 1 else '禁用'))
    if ap.exists():
        allow = {l.strip() for l in read(ap).splitlines() if l.strip() and not l.startswith('#')}

    legend = ''
    for p in md:
        if Path(p).name.lower() == 'readme.md':
            legend = read(p); break

    # ---- 差分门：只查改动行（--diff-base DIR 或 --diff-git REV）----
    if any(a.startswith('--diff-base') or a.startswith('--diff-git') for a in argv):
        tp = next((p for p in md if Path(p).name.startswith('13-')), None)
        ltxt = read(str(tp)) if tp else ''
        legend_ids = set(re.findall(r'\b[A-Z]{1,2}\d{1,2}[a-z]?\b', ltxt))
        fams_reg = set()
        for l in ltxt.splitlines():
            cell = l.split('|')[1] if l.count('|') > 2 else ''
            for a, _b in re.findall(r'\b([A-Z]{1,3})\d{1,2}\s*[–\-—~]\s*([A-Z]{1,3})\d{1,2}\b', cell):
                fams_reg.add(a)
        if '--diff-git' in argv:
            added = _added_lines_git(root, argv[argv.index('--diff-git') + 1])
        else:
            added = _added_lines(root, argv[argv.index('--diff-base') + 1])
        diss, n_add = diff_issues(root, added, banned, legend_ids, fams_reg)
        for lvl, code, _ln, msg in diss:
            print(f'[{lvl}] {code} {msg}')
        nf = sum(1 for d in diss if d[0] == 'FAIL')
        nw = sum(1 for d in diss if d[0] == 'WARN')
        print(f'DIFF added={n_add} FAIL={nf} WARN={nw}')
        return 1 if nf else 0

    issues = []
    for p in md:
        issues += check_file(p, legend, banned)

    reg, defs = registry_issues(md, allow)
    issues += reg

    issues += ref_issues(md)      # CK19 节级引用解析
    issues += term_issues(md)     # CK20 术语使用
    issues += gen_issues(md)      # CK21 生成块新鲜度 + CK22 族区间 vs 正文成员
    issues += outside_id_issues(root, md)      # CK23 表外编号
    issues += tool_help_issues(root)           # CK24 工具 --help 自述
    issues += term_source_issues(md)           # CK25 术语出处可解析
    issues += template_family_issues(root, md)  # CK26 模板编号不越族

    used = set()
    for p in md:
        used |= set(ID_TOK.findall(read(p)))
    fams_ok = set()
    for p in md:
        for l in read(p).splitlines():
            if not l.lstrip().startswith('|'):
                continue
            cell = l.split('|')[1] if l.count('|') > 1 else ''
            for a, n1, b, n2 in re.findall(r'\b([A-Z]{1,3})(\d{1,2})\s*[–\-—~]\s*([A-Z]{1,3})(\d{1,2})\b', cell):
                if a == b and int(n1) <= int(n2):
                    fams_ok |= {f'{a}{i}' for i in range(int(n1), int(n2) + 1)}
    reg_fams = {re.sub(r'\d+', '', t) for t in fams_ok}
    _decl = _declared_families(root) or {}
    fams_ok |= {f'{pre}{n}' for pre, nums in _decl.items() for n in nums}
    undef = sorted(t for t in used if t not in defs and t not in fams_ok)
    if undef:
        issues.append(('WARN', 'CK12', 0, f'引用但无定义行的编号 {len(undef)} 个：{undef[:10]}'))

    maxsec = {}
    for p in md:
        nums = [int(x) for x in re.findall(r'^## (\d+)\.', read(p), re.M)]
        if nums:
            maxsec[Path(p).name] = max(nums)
            gaps = [i for i in range(1, max(nums) + 1) if i not in nums]
            if gaps:
                issues.append(('FAIL', 'CK5', 0, f'{Path(p).name} 章节号缺 {gaps}'))

    fams = set(); reg_fams = set()
    for p in md:
        fams |= set(re.findall(r'([A-Z])[0-9]\s*[–\-—~]\s*[A-Z][0-9]', read(p)))
    reg_fams = set()
    for p in md:
        if not Path(p).name.startswith('13-'):
            continue
        for l in read(p).splitlines():
            if l.lstrip().startswith('|') and l.count('|') > 2:
                for a, _b in re.findall(r'\b([A-Z]{1,3})\d{1,2}\s*[–\-—~]\s*([A-Z]{1,3})\d{1,2}\b', l.split('|')[1]):
                    reg_fams.add(a)
    if len(fams) > len(reg_fams) + 1:
        issues.append(('WARN', 'CK4', 0,
                       f'字母记号族 {len(fams)} 套，登记表只登记了 {len(reg_fams)} 族：多出 {sorted(fams - reg_fams)}'))

    if any(Path(p).name == 'MANIFEST.md' for p in md):
        need = ['tools/doc_consistency_check.py', 'tools/pack_deliverable.sh']
        miss = [n for n in need if not (root / n).exists()]
        if miss:
            issues.append(('FAIL', 'CK16', 0, f'交付包缺必备入口 {miss}（读者无法复现这道门）'))

    if VERSION != 'v0.0':
        for p in md:
            if Path(p).name.startswith(PROCESS_DOC):
                continue
            bad = set()
            for line in read(p).splitlines():
                if '版本' not in line and 'Version' not in line:
                    continue
                for t in re.findall(r'\bv\d+\.\d+(?:[a-z])?\b', line):
                    if t != VERSION:
                        bad.add(t)
            head = '\n'.join(read(p).splitlines()[:6])
            for t in re.findall(r'\bv\d+\.\d+(?:[a-z])?\b', head):
                if t != VERSION:
                    bad.add(t)
            bad = sorted(bad)
            if bad:
                issues.append(('FAIL', 'CK17', 0,
                               f'{Path(p).name} 版本号 {sorted(bad)} ≠ 统一版本 {VERSION}（口径在 10 章版本行）'))
        mt0 = next((read(p) for p in md if Path(p).name == 'MANIFEST.md'), '')
        mv = re.search(r'版本：(v\d+\.\d+(?:[a-z])?)', mt0)
        if mt0 and (not mv or mv.group(1) != VERSION):
            issues.append(('FAIL', 'CK17', 0,
                           f'MANIFEST 版本行 {mv.group(1) if mv else "缺失"} ≠ {VERSION}'))

    mf = next((p for p in md if Path(p).name == 'MANIFEST.md'), None)
    if mf:
        mt = read(mf); meas = measure(str(Path(mf).parent))
        if meas is None:
            issues.append(('FAIL', 'CK2', 0, '零对象：无法复算，判 UNKNOWN'))
        else:
            total_n, md_n, chars = meas
            at_n = total_n - md_n
            chars += len(read(mf))
            m = re.search(r'文件数：(\d+)（(\d+) md \+ (\d+) 附件', mt)
            if m and (int(m.group(1)), int(m.group(2)), int(m.group(3))) != (total_n + 1, md_n + 1, at_n):
                issues.append(('FAIL', 'CK2', 0,
                               f'MANIFEST 文件数 {m.groups()} ≠ 复算（合计 {total_n+1} = md {md_n+1} + 附件 {at_n}，均含 MANIFEST 自身）'))
            m = re.search(r'正文总字符：([\d,]+)', mt)
            if m and int(m.group(1).replace(',', '')) != chars:
                issues.append(('FAIL', 'CK2', 0, f'MANIFEST 声称 {m.group(1)}，复算 {chars:,}'))
            listed = set(re.findall(r'^\| `([^`]+)` \|', mt, re.M))
            actual = {x.relative_to(Path(mf).parent).as_posix() for x in all_files(str(Path(mf).parent))}
            bad_sep = [k for k in list(actual) + list(listed) if chr(92) in k]
            # 第二处：README 目录块；第三处：解包比对用的 toc_meta / registry 路径表
            rp = root / 'README.md'
            if rp.is_file():
                tb = _gen_block(rp.read_text(encoding='utf-8'), 'toc') or ''
                bad_sep += [ln.strip() for ln in tb.splitlines() if chr(92) in ln]
            ap = next((p for p in root.glob('12-*.md')), None)
            if ap is not None:
                for ln in ap.read_text(encoding='utf-8').splitlines():
                    if ln.lstrip().startswith('|') and chr(92) in ln:
                        bad_sep.append('12 章表行')
            if bad_sep:
                issues.append(('FAIL', 'CK27', 0,
                               f'路径未归一为 POSIX 斜杠（Windows 口径，含反斜杠）：{bad_sep[:3]}'))
            extra = sorted(actual - listed)
            if extra:
                issues.append(('FAIL', 'CK18', 0,
                               f'包内有 {len(extra)} 个未登记文件（无哈希、解包不核验）：{extra[:5]}'))
            m = re.search(r'术语表条目：(\d+)', mt)
            tp = next((p for p in md if Path(p).name.startswith('13-')), None)
            tm = len([l for l in read(tp).splitlines() if TERM_ROW.match(l)]) if tp else 0
            if m and int(m.group(1)) != tm:
                issues.append(('FAIL', 'CK2', 0, f'MANIFEST 术语 {m.group(1)} ≠ 实测 {tm}'))


        probe, tool = ext_hash(Path(mf))
        sh = tool if probe else None
        if sh:
            bad = 0
            for l in mt.splitlines():
                m = re.match(r'\| `([^`]+)` \| [\d,]+ \| [\d,]+ \| `([0-9a-f]{16})` \|', l)
                if not m:
                    continue
                fp = Path(mf).parent / m.group(1)
                got = ext_hash(fp)[0] or '' 
                if got != m.group(2):
                    bad += 1
                    issues.append(('FAIL', 'CK15', 0, f'第二来源（sha256sum）不一致：{m.group(1)}'))
            if not bad:
                issues.append(('INFO', 'CK15', 0, f'第二来源（系统 {tool}）复算通过，共 {len(mt.splitlines())} 行扫描'))
        else:
            issues.append(('WARN', 'CK15', 0,
                           '第二来源未执行：本机无 sha256sum/shasum/certutil。此项**不是通过**，只说明未独立核验'))

        # CK28：脚本里实际用到的 CK 编号，必须在登记表（13 章登记表，由 check_registry.py 生成）里
        try:
            src = Path(__file__).read_text(encoding='utf-8')
            used = set(re.findall(r"['\"](CK\d+)['\"]", src))
            tbl_txt = (Path(root) / '13-术语表.md').read_text(encoding='utf-8')
            tabled = set(re.findall(r'\| (CK\d+) \|', tbl_txt))
            lack = sorted(used - tabled)
            if lack:
                issues.append(('FAIL', 'CK28', 0, f'脚本用了登记表里没有的检查编号：{lack}'))
        except Exception as e:  # 表读不到不该让整份检查崩
            issues.append(('WARN', 'CK28', 0, f'编号一致性自检未执行：{e}'))

        issues.extend(check_defsite(root))
        issues.extend(check_registry_selfref(root))

    noanchor = 0
    for p in md:
        t = read(p)
        for m in re.finditer(r'(?<![#\d])\b\d{2,}\b(?!\s*(年|月|日|条|章|节|%|px|KB|MB|GB))', t):
            seg = t[max(0, m.start() - 120): m.end() + 120]
            if not re.search(r'(口径|实测|估算|约|上限|非账单|来源|按|据|共|其中|条|个|份|次|行|字|K)', seg):
                noanchor += 1
    issues.append(('INFO', 'CK8', 0, f'疑似无口径数字 {noanchor} 处（仅计数）'))

    fails = [i for i in issues if i[0] == 'FAIL']
    warns = [i for i in issues if i[0] == 'WARN']
    if as_json:
        print(json.dumps({'fail': len(fails), 'warn': len(warns),
                          'issues': [{'level': a, 'code': c, 'msg': d} for a, c, _, d in issues]},
                         ensure_ascii=False, indent=1))
    else:
        for lvl, code, _, msg in sorted(issues, key=lambda x: (x[0] != 'FAIL', x[1])):
            print(f'[{lvl}] {code} {msg}')
        print(f'\nRESULT files={len(md)} FAIL={len(fails)} WARN={len(warns)}')
    return 1 if fails else 0


if __name__ == '__main__':
    if any(a in ('-h', '--help') for a in sys.argv[1:]):
        print("用法：python3 tools/doc_consistency_check.py <包目录>    # rc=0 通过 / 1 有 FAIL / 2 跑不起来")
        sys.exit(0)

    sys.exit(main(sys.argv))
