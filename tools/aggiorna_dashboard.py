#!/usr/bin/env python3
"""Inserisce lead, note e lavagna nella dashboard.
Uso: python3 tools/aggiorna_dashboard.py <index.html scaricato> <file da pubblicare>
Riscrive SOLO il blocco fra ROUTINE-DATA-START e ROUTINE-DATA-END; il resto resta identico."""
import json, sys

START, END = '// ROUTINE-DATA-START', '// ROUTINE-DATA-END'


def js(value):
    # "<" va codificato: un "</script>" o "<!--" nei testi romperebbe la pagina
    out = json.dumps(value, ensure_ascii=False).replace('<', '\\u003c')
    return out.replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def main(src, dst):
    html = open(src, encoding='utf-8', newline='').read()
    if html.count(START) != 1 or html.count(END) != 1:
        sys.exit('ERRORE: marcatori ROUTINE-DATA mancanti o doppi, non pubblicare')
    leads = json.load(open('data/leads.json', encoding='utf-8'))
    notes = json.load(open('data/daily_notes.json', encoding='utf-8'))
    board = open('data/lavagna.md', encoding='utf-8').read()
    if not leads or not notes or '## Regole apprese' not in board:
        sys.exit('ERRORE: dati vuoti o lavagna senza "## Regole apprese", non pubblicare')
    a = html.index(START)
    a = html.index('\n', a) + 1
    b = html.rindex('\n', 0, html.index(END)) + 1
    block = ('  var EMBEDDED_LEADS = %s;\n  var EMBEDDED_NOTES = %s;\n  var EMBEDDED_BOARD = %s;\n'
             % (js(leads), js(notes), js(board)))
    with open(dst, 'w', encoding='utf-8', newline='') as f:
        f.write(html[:a] + block + html[b:])
    print('OK: %d lead, %d note, lavagna di %d righe' % (len(leads), len(notes), board.count('\n')))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
