# md_table_to_html.py
# Notepad++ PythonScript script
#
# Converts a generic markdown/pipe table into an HTML <table>, wrapped in
# [code] / [/code] tags, e.g.:
#
#   | Col A | Col B |
#   |---|---|
#   | 1  | 2  |
#
# becomes:
#
#   [code]
#   <table border="1" cellpadding="4" cellspacing="0">
#     <tr>
#       <th>Col A</th>
#       <th>Col B</th>
#     </tr>
#     <tr>
#       <td>1</td>
#       <td>2</td>
#     </tr>
#   </table>
#   [/code]
#
# Works with any table (any headers, any number of columns/rows) - it does
# not assume any particular column names.
#
# USAGE
#   1. Install the "Python Script" plugin via Plugins > Plugins Admin.
#   2. Plugins > Python Script > New Script... name it md_table_to_html
#      and paste this file's contents in, OR copy this file directly into:
#        %APPDATA%\Notepad++\plugins\config\PythonScript\scripts\
#   3. Select your markdown table text in the editor (or select nothing to
#      convert the whole file).
#   4. Run Plugins > Python Script > Scripts > md_table_to_html
#   5. The selection is replaced with the converted HTML.
#
#   Optional: Plugins > Python Script > Configuration... move this script to
#   "Menu items" and assign it a keyboard shortcut for one-key conversion.

import re


def get_source_text():
    sel = editor.getSelText()
    if sel and sel.strip():
        return sel, True
    return editor.getText(), False


def split_into_rows(text):
    lines = [ln.strip() for ln in text.replace("\r\n", "\n").replace("\r", "\n").split("\n") if ln.strip()]

    # Fallback for tables that got flattened onto a single line (a common
    # copy/paste artifact). Adjacent pipe-delimited rows squashed together
    # look like "...| |---..." or "...| | 219 ..." at the row boundary,
    # so split there.
    if len(lines) <= 1 and lines:
        flattened = lines[0]
        parts = re.split(r'\|\s*\|', flattened)
        rows = []
        for i, part in enumerate(parts):
            part = part.strip()
            part = part if part.startswith('|') else '|' + part
            part = part if part.endswith('|') else part + '|'
            rows.append(part)
        return rows

    return lines


def is_separator_row(cells):
    # Header-separator row: cells made up only of dashes/colons, e.g. ---, :---:
    if not cells:
        return False
    for c in cells:
        c = c.strip()
        if c and not re.match(r'^:?-{1,}:?$', c):
            return False
    return True


def parse_row(line):
    line = line.strip()
    if line.startswith('|'):
        line = line[1:]
    if line.endswith('|'):
        line = line[:-1]
    return [c.strip() for c in line.split('|')]


def escape_html(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def convert(text):
    raw_rows = split_into_rows(text)
    table_rows = [r for r in raw_rows if '|' in r]
    if not table_rows:
        return None

    parsed = [parse_row(r) for r in table_rows]
    header = parsed[0]
    body = parsed[1:]
    if body and is_separator_row(body[0]):
        body = body[1:]

    out = []
    out.append('[code]')
    out.append('<table border="1" cellpadding="4" cellspacing="0">')
    out.append('  <tr>')
    for h in header:
        out.append('    <th>%s</th>' % escape_html(h))
    out.append('  </tr>')
    for row in body:
        out.append('  <tr>')
        for i in range(len(header)):
            val = row[i] if i < len(row) else ''
            out.append('    <td>%s</td>' % escape_html(val))
        out.append('  </tr>')
    out.append('</table>')
    out.append('[/code]')
    return '\n'.join(out)


text, had_selection = get_source_text()
result = convert(text)

if result is None:
    notepad.messageBox(
        'No markdown table found. Select a pipe-delimited table (with a header row) and try again.',
        'Markdown to HTML'
    )
else:
    if had_selection:
        editor.replaceSel(result)
    else:
        editor.setText(result)