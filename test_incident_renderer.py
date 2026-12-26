from incident_renderer import render
page = render([{'id': '1', 'severity': 'high', 'summary': '<script>'}])
assert 'high: 1' in page and '&lt;script&gt;' in page and ('<script>' not in page)
print('Dashboard tests passed')
