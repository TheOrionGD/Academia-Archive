# -*- coding: utf-8 -*-
"""
Script to build the comprehensive IEEE-formatted Research Paper text file (.txt):
'Walmerklx — Cryptographic Security Framework for AI Agents'
Solely based on the Walmerklx repository, deliverables, and benchmark data.
"""

import os
from paper_content import TITLE, AUTHORS, ABSTRACT, KEYWORDS, TABLE_I, TABLE_II, TABLE_III, TABLE_IV, TABLE_V, FIGURES, REFERENCES
from paper_sections import SECTION_I_TEXT, SECTION_II_TEXT, SECTION_III_TEXT, SECTION_IV_TEXT, SECTION_V_TEXT, SECTION_VI_TEXT, SECTION_VII_TEXT

BASE_DIR = r"o:\PROJECTS\Walmerklx"
OUT_PATHS = [
    os.path.join(BASE_DIR, "DELIVERABLES", "Research", "Walmerklx_Research_Paper.txt"),
    os.path.join(BASE_DIR, "DELIVERABLES", "Walmerklx_Research_Paper.txt")
]

def format_ascii_table(table_data):
    headers = table_data["headers"]
    rows = table_data["rows"]
    
    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            if idx < len(col_widths):
                col_widths[idx] = max(col_widths[idx], len(str(cell)))
            else:
                col_widths.append(len(str(cell)))
                
    # Add padding
    col_widths = [w + 2 for w in col_widths]
    
    border_thick = "+" + "+".join("=" * w for w in col_widths) + "+"
    border_thin = "+" + "+".join("-" * w for w in col_widths) + "+"
    
    lines = []
    lines.append(f"TABLE {table_data['num']}")
    lines.append(table_data['title'])
    lines.append(border_thick)
    
    # Header row
    h_str = "|" + "|".join(f" {h:<{col_widths[i]-1}}" for i, h in enumerate(headers)) + "|"
    lines.append(h_str)
    lines.append(border_thick)
    
    # Data rows
    for row in rows:
        r_str = "|" + "|".join(f" {str(row[i]):<{col_widths[i]-1}}" if i < len(row) else f" {' ':<{col_widths[i]-1}}" for i in range(len(headers))) + "|"
        lines.append(r_str)
        lines.append(border_thin)
        
    return "\n".join(lines)

def build_paper_text():
    out = []
    separator_major = "=" * 80
    separator_minor = "-" * 80
    
    # Document Header
    out.append(separator_major)
    out.append(f"   {TITLE.upper()}")
    out.append("   IEEE Conference Formatted Technical Research Paper")
    out.append(separator_major)
    out.append("")
    
    # Title
    out.append(TITLE)
    out.append("")
    
    # Authors
    author_lines = []
    for idx, a in enumerate(AUTHORS, 1):
        author_lines.append(f"[{idx}] {a['name']}")
        author_lines.append(f"    {a['dept']}")
        author_lines.append(f"    {a['org']}")
        author_lines.append(f"    {a['loc']}")
        author_lines.append(f"    Email: {a['email']}")
        author_lines.append("")
    out.append("\n".join(author_lines))
    out.append(separator_minor)
    out.append("")
    
    # Abstract
    out.append("ABSTRACT")
    out.append(separator_minor)
    out.append(ABSTRACT)
    out.append("")
    out.append(f"KEYWORDS: {KEYWORDS}")
    out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section I
    out.append("SECTION I: INTRODUCTION")
    out.append(separator_minor)
    for p in SECTION_I_TEXT:
        out.append(p)
        out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section II
    out.append("SECTION II: BACKGROUND, RELATED WORK AND THREAT TAXONOMY")
    out.append(separator_minor)
    for p in SECTION_II_TEXT:
        out.append(p)
        out.append("")
    out.append(format_ascii_table(TABLE_I))
    out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section III
    out.append("SECTION III: WALMERKLX SYSTEM ARCHITECTURE & CRYPTOGRAPHIC FOUNDATIONS")
    out.append(separator_minor)
    for p in SECTION_III_TEXT:
        out.append(p)
        out.append("")
    out.append(format_ascii_table(TABLE_II))
    out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section IV
    out.append("SECTION IV: PRODUCTION MULTI-AGENT SWARMS & GOVERNANCE")
    out.append(separator_minor)
    for p in SECTION_IV_TEXT:
        out.append(p)
        out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section V
    out.append("SECTION V: EMPIRICAL BENCHMARK & EXPERIMENTAL RESULTS")
    out.append(separator_minor)
    for p in SECTION_V_TEXT:
        out.append(p)
        out.append("")
    out.append(format_ascii_table(TABLE_III))
    out.append("")
    out.append(format_ascii_table(TABLE_IV))
    out.append("")
    out.append(format_ascii_table(TABLE_V))
    out.append("")
    
    # Figure Descriptions and Citations
    out.append("EMBEDDED OPERATIONAL FIGURES & BENCHMARK VISUALIZATIONS:")
    out.append(separator_minor)
    for fig in FIGURES:
        out.append(f"[Figure {fig['id']}] Path: figures/{fig['file']}")
        out.append(f"Caption: {fig['title']}")
        out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section VI
    out.append("SECTION VI: DISCUSSION & OPERATIONAL RESILIENCE")
    out.append(separator_minor)
    for p in SECTION_VI_TEXT:
        out.append(p)
        out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section VII
    out.append("SECTION VII: CONCLUSION & FUTURE WORK")
    out.append(separator_minor)
    for p in SECTION_VII_TEXT:
        out.append(p)
        out.append("")
    out.append(separator_major)
    out.append("")
    
    # Section VIII: References
    out.append("SECTION VIII: REFERENCES")
    out.append(separator_minor)
    for ref in REFERENCES:
        out.append(ref)
        out.append("")
    out.append(separator_major)
    out.append("[END OF RESEARCH PAPER: WALMERKLX SYSTEM v2.0]")
    
    full_text = "\n".join(out)
    return full_text

if __name__ == "__main__":
    paper_text = build_paper_text()
    for path in OUT_PATHS:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(paper_text)
        print(f"Successfully generated: {path} (Characters: {len(paper_text)})")
