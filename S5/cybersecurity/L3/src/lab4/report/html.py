"""Samowystarczalny HTML do przesłania na ePortal (obrazy jako data URI)."""
from __future__ import annotations
import base64
import html as html_escape
import mimetypes
from pathlib import Path
import re
import mistune

STYLE = r'''
:root { color-scheme:light; }
* { box-sizing:border-box; }
body { color:#263243; font:16px/1.65 -apple-system, BlinkMacSystemFont, "Segoe UI",Arial,sans-serif;
       background:#edf1f5; margin:0; }
main { max-width:1090px; background:white; margin:28px auto 50px; padding:40px 54px 70px;
       box-shadow:0 10px 35px rgba(24,40,60,.08); border-radius:12px; }
h1 {color:#173e68; font-size:2rem; line-height:1.25; margin-top:0; letter-spacing:-.035em;}
h2 {font-size:1.48rem; color:#174c7d; border-bottom:2px solid #cee0ec; padding-bottom:9px; margin-top:2.4rem;}
h3 {font-size:1.18rem; color:#244b70; margin-top:2rem;}
h4 {font-size:1.06rem; color:#244b70; margin-top:1.4rem;}
p {margin:12px 0;}
img {display:block; width:100%; max-width:100%; height:auto; margin:16px auto 6px; border-radius:4px;}
p:has(> img) { margin-bottom:1px; }
p:has(> em):has(+ h4) { color:#526b7d; }
table {border-collapse:collapse; width:100%; margin:17px 0 23px; font-size:.9rem;}
th,td {padding:9px 10px; border-bottom:1px solid #d9e1e9; vertical-align:middle;}
th {font-weight:700; text-align:left; background:#e8f1f8; color:#284763; position:sticky; top:0;}
tr:nth-child(even) {background:#f8fafc;}
td[rowspan] {background:#e9f1f8; color:#204b73; font-weight:700; border-right:1px solid #d6e3ed;}
code {background:#eef4f8; padding:2px 4px; color:#143f66; border-radius:3px; overflow-wrap:anywhere;}
pre {padding:13px 16px; white-space:pre-wrap; background:#17273b; color:#eaf0f7; border-radius:7px;}
pre code {background:transparent;color:inherit;padding:0;}
blockquote {border-left:3px solid #5890b9; background:#f2f7fa; padding:9px 18px; margin-left:0;}
strong {color:#142f49;} em {color:#526878;}
@media(max-width:700px){ main{margin:0;padding:22px 15px;border-radius:0;} table{font-size:.75rem;} td,th{padding:6px 5px;} }
@media print {body{background:white;} main{margin:0;max-width:none;padding:0;box-shadow:none;} th{position:static;} }
'''


def standalone(markdown_text: str, base_directory: Path, title='Laboratorium 4 — RSA') -> str:
    parser=mistune.create_markdown(escape=False, plugins=['table','strikethrough'])
    inner=parser(markdown_text)
    def _replace(match):
        relative=match.group(1)
        if not re.fullmatch(r'figury/[\w.\-]+\.png',relative):
            raise ValueError('Niedozwolona ścieżka obrazka: ' + relative)
        file=base_directory / relative
        if not file.is_file():
            raise FileNotFoundError(f'Wykres nie istnieje: {file}')
        encoded=base64.b64encode(file.read_bytes()).decode('ascii')
        return 'src="data:image/png;base64,'+encoded+'"'
    inner=re.sub(r'src="(figury/[^"<>]+\.png)"',_replace,inner)
    return ('<!doctype html>\n<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width, initial-scale=1"><title>'+html_escape.escape(title)+'</title><style>'+
            STYLE+'</style></head><body><main>'+inner+'</main></body></html>')
