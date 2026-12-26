import html
from collections import Counter
from pathlib import Path

def render(incidents):
    counts = Counter((x['severity'] for x in incidents))
    summary = ''.join((f'<li>{html.escape(k)}: {v}</li>' for k, v in sorted(counts.items())))
    rows = ''.join(('<tr>' + ''.join(('<td>' + html.escape(str(x[k])) + '</td>' for k in ('id', 'severity', 'summary'))) + '</tr>' for x in incidents))
    return '<!doctype html><html><meta charset="utf-8"><title>SOC Dashboard</title><style>body{font:16px system-ui;background:#101827;color:#eee;margin:40px}table{border-collapse:collapse;width:100%}td,th{padding:14px;border-bottom:1px solid #334}h1{color:#93c5fd}</style><h1>Incident overview</h1><ul>' + summary + '</ul><table><tr><th>ID</th><th>Severity</th><th>Summary</th></tr>' + rows + '</table></html>'
if __name__ == '__main__':
    Path('dashboard.html').write_text(render([{'id': 'INC-1', 'severity': 'high', 'summary': 'Repeated failed login'}, {'id': 'INC-2', 'severity': 'low', 'summary': 'Configuration change'}]), encoding='utf-8')
    print('Open dashboard.html')
