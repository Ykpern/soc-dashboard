"""Create an escaped security incident report, aggregate severity and incident ownership, and quantify open review workload."""
from collections import Counter
from app import render

def run(data):
    incidents = data['incidents']
    open_items = [x for x in incidents if x.get('state') != 'closed']
    counts = Counter((x['severity'] for x in incidents))
    owners = Counter((x.get('owner', 'unassigned') for x in open_items))
    priority = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
    queue = sorted(open_items, key=lambda x: (priority.get(x['severity'], 9), x['id']))
    return {'total': len(incidents), 'severity': dict(counts), 'open_by_owner': dict(owners), 'review_queue': [x['id'] for x in queue], 'html': render(incidents)}
