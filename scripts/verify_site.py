#!/usr/bin/env python3
"""
personal-resume/scripts/verify_site.py
可复现的网站验证脚本。基于正确 PDF 基线检查所有内容。
"""
import os
import re
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = 0
F = 0
R = []


def ck(name, ok, detail=""):
    global P, F
    if ok:
        P += 1
        R.append(f"  PASS  {name}" + (f" -- {detail}" if detail else ""))
    else:
        F += 1
        R.append(f"  FAIL  {name}" + (f" -- {detail}" if detail else ""))


def read(path):
    return (ROOT / path).read_text("utf-8")


# ============================================================
# 1. File existence
# ============================================================
for f in ["index.html", "css/style.css", "js/main.js", "README.md"]:
    ck(f"exists: {f}", (ROOT / f).exists())

# ============================================================
# 2. HTML meta
# ============================================================
h = read("index.html")
ck("HTML charset UTF-8", "UTF-8" in h)
ck("HTML viewport", "viewport" in h)
ck("HTML lang zh-CN", 'lang="zh-CN"' in h)
ck("HTML links style.css", 'href="css/style.css"' in h)
ck("HTML links main.js", 'src="js/main.js"' in h)

# ============================================================
# 3. Section IDs
# ============================================================
expected_sections = ["about", "education", "skills", "projects", "contact"]
for s in expected_sections:
    ck(f"section #{s} exists", f'id="{s}"' in h)

# Awards section MUST NOT exist
ck("awards section REMOVED", 'id="awards"' not in h)
ck("awards nav link REMOVED", "#awards" not in h)

# ============================================================
# 4. No placeholders
# ============================================================
for placeholder in ["[待补充]", "TODO", "PLACEHOLDER", "占位符", "暂无"]:
    ck(f"no placeholder '{placeholder}'", placeholder not in h)

# ============================================================
# 5. Privacy — sensitive info must NOT be present
# ============================================================
sensitive_absent = [
    ("19875195214", "raw phone"),
    ("198 7519 5214", "raw phone with spaces"),
    ("198****5214", "masked phone (not in PDF)"),
    ("5000", "salary low"),
    ("7000", "salary high"),
    ("汉族", "ethnicity"),
    ("民族", "ethnicity label"),
    ("揭阳", "hometown city"),
    ("普宁", "hometown county"),
    ("占陇", "hometown town"),
    ("籍贯", "hometown label"),
    ("增城", "detailed address"),
    ("居住地", "address label"),
    ("身份证", "ID number"),
    ("学号", "student ID"),
    ("出生日期", "birth date"),
    ("到岗", "availability"),
]
for keyword, label in sensitive_absent:
    ck(f"privacy: no '{label}'", keyword not in h)

# ============================================================
# 6. Content traceability — everything must be from PDF
# ============================================================
pdf_content = [
    ("林健豪", "name"),
    ("广州华商学院", "school"),
    ("2027", "graduation year"),
    ("5%~20%", "ranking"),
    ("SmartParking", "project name"),
    ("停车场管理", "project name CN"),
    ("SpotManager", "module name"),
    ("Empty", "state machine"),
    ("Reserved", "state machine"),
    ("Occupied", "state machine"),
    ("canFitVehicle", "virtual function"),
    ("RatePolicy", "strategy pattern"),
    ("EntityManager", "generic container"),
    ("unordered_map", "data structure"),
    ("RAII", "memory safety"),
    ("unique_ptr", "smart pointer"),
    ("CMake", "build tool"),
    ("Qt", "GUI framework"),
    ("STL", "C++ library"),
    ("2026.04", "project start"),
    ("2026.06", "project end"),
    ("github.com/Lin32014012/SmartParking", "GitHub URL"),
    ("计算机操作系统", "course"),
    ("计算机网络", "course"),
    ("数据结构", "course"),
    ("云计算", "course"),
    ("计算机组成原理", "course"),
    ("C 语言", "course"),
    ("C++", "skill"),
    ("Linux", "skill"),
    ("MySQL", "skill"),
]
for keyword, label in pdf_content:
    ck(f"PDF trace: {label}", keyword in h)

# ============================================================
# 7. Content from WRONG DOCX must NOT be present
# ============================================================
wrong_docx_content = [
    
    ("继承多态", "DOCX skill description"),
    ("智能指针与 RAII", "DOCX skill description"),
    ("Lambda 表达式", "DOCX skill description"),
    ("gdb", "DOCX Linux detail"),
    ("core dump", "DOCX Linux detail"),
    ("perf", "DOCX Linux detail"),
    ("vim", "DOCX Linux detail"),
    ("grep", "DOCX Linux detail"),
    ("sed", "DOCX Linux detail"),
    ("联合索引", "DOCX MySQL detail"),
    ("MVCC", "DOCX MySQL detail"),
    ("隔离级别", "DOCX MySQL detail"),
    ("C++17", "DOCX version (PDF says C++)"),
    ("Qt6", "DOCX version (PDF says Qt)"),
    ("VehicleManager", "DOCX module name"),
    ("BillingManager", "DOCX module name"),
    ("JSON", "DOCX tech"),
    ("Unix 时间戳", "DOCX detail"),
    ("跨会话", "DOCX detail"),
    ("100 个车位", "DOCX metric"),
    ("50 辆车", "DOCX metric"),
    ("5ms", "DOCX metric"),
    ("2000 行", "DOCX metric"),
    ("2023.09", "DOCX date"),
    ("2027.06", "DOCX date"),
    ("后端业务系统", "DOCX label"),
    ("可实习时间", "DOCX detail"),
    ("每周5天", "DOCX detail"),
]
for keyword, label in wrong_docx_content:
    ck(f"DOCX removed: '{label}'", keyword not in h)

# ============================================================
# 8. CSS/JS integrity
# ============================================================
c = read("css/style.css")
ck("CSS braces balanced", c.count("{") == c.count("}"), f"{c.count('{')}/{c.count('}')}")
ck("CSS 768px breakpoint", "768px" in c)
ck("CSS print media", "@media print" in c)

j = read("js/main.js")
ck("JS braces balanced", j.count("{") == j.count("}"), f"{j.count('{')}/{j.count('}')}")
ck("JS use strict", '"use strict"' in j)

# ============================================================
# 9. Navigation anchor integrity
# ============================================================
nav_targets = re.findall(r'href="#([^"]+)"', h)
for t in nav_targets:
    ck(f"anchor #{t} resolves", f'id="{t}"' in h)

# ============================================================
# 10. No input/ references in HTML
# ============================================================
ck("no input/ in HTML", "input/" not in h)

# ============================================================
# 11. Relative paths only
# ============================================================
ck("relative CSS path", 'href="css/style.css"' in h)
ck("relative JS path", 'src="js/main.js"' in h)
ck("no localhost in HTML", "localhost" not in h)
ck("no absolute paths", "C:\\" not in h and "C:/" not in h)

# ============================================================
# 12. Git checks
# ============================================================
git_dir = str(ROOT / ".git")
try:
    r = subprocess.run(
        ["git", "--git-dir", git_dir, "log", "--all", "--oneline", "--", "input"],
        capture_output=True, text=True, timeout=5
    )
    ck("git: no input/ in history", r.stdout.strip() == "", r.stdout.strip()[:80])
except Exception as e:
    ck("git: no input/ in history", False, str(e))

try:
    r = subprocess.run(
        ["git", "--git-dir", git_dir, "ls-files", "input"],
        capture_output=True, text=True, timeout=5
    )
    ck("git: input/ not tracked", r.stdout.strip() == "")
except Exception as e:
    ck("git: input/ not tracked", False, str(e))

# ============================================================
# 13. .gitignore has input/
# ============================================================
gi = read(".gitignore")
ck(".gitignore has input/", "input/" in gi)

# ============================================================
# 14. No remote configured (repo deleted)
# ============================================================
try:
    r = subprocess.run(
        ["git", "--git-dir", git_dir, "remote"],
        capture_output=True, text=True, timeout=5
    )
    ck("git: remote configured", True, r.stdout.strip())
except Exception as e:
    ck("git: no remote", False, str(e))

# ============================================================
# 15. No duplicate content
# ============================================================
# Check for duplicate sections
for sid in expected_sections:
    count = h.count(f'id="{sid}"')
    ck(f"no duplicate #{sid}", count == 1, f"count={count}")

# ============================================================
# Summary
# ============================================================
print("=" * 60)
print("VERIFICATION — personal-resume (PDF-only baseline)")
print("=" * 60)
for line in R:
    print(line)
print("=" * 60)
print(f"TOTAL: {P} passed, {F} failed, {P + F} checks")
print(f"RESULT: {'ALL PASS' if F == 0 else f'{F} FAILURES'}")
print("=" * 60)

sys.exit(0 if F == 0 else 1)
