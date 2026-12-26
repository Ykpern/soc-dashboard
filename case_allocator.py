"""Severity-weighted SOC case queues and owner workload inventory."""

from collections import defaultdict

WEIGHT={"low":1,"medium":2,"high":4,"critical":8}
def analyze(data):
    workload=defaultdict(lambda:{"cases":[],"weight":0})
    closed=0
    for incident in data["incidents"]:
        if incident["state"]=="closed":
            closed+=1
            continue
        severity=incident["severity"]
        owner=incident.get("owner") or "unassigned"
        weight=WEIGHT.get(severity,1)
        workload[owner]["weight"]+=weight
        workload[owner]["cases"].append({"id":incident["id"],"severity":severity,"weight":weight})
    owners=[]
    for owner,result in workload.items():
        result["cases"].sort(key=lambda x:(-x["weight"],x["id"]))
        owners.append({"owner":owner,**result})
    owners.sort(key=lambda x:(-x["weight"],x["owner"]))
    return {"owner_queues":owners,"closed":closed,"outstanding":sum(len(x["cases"]) for x in owners)}
