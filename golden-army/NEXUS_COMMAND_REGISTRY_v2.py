#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NEXUS_COMMAND_REGISTRY v2.0 — register, audit, freeze."""
import argparse,datetime,hashlib,json
from pathlib import Path
COPYRIGHT="© 2026 Hamilton Brandon / Golden Army Protocol - All Rights Reserved"
PROJECT="The Nexus Generation: GaiaSSoul"; SERIES="The Nexus of Gaia"; IP_ID="137451921129154222|040592|433855274"
def digest(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def records(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--db",default="./registry/commands.jsonl")
 sp=ap.add_subparsers(dest="cmd",required=True)
 r=sp.add_parser("register");r.add_argument("--id",required=True);r.add_argument("--name",required=True);r.add_argument("--version",required=True);r.add_argument("--type",required=True);r.add_argument("--source",required=True);r.add_argument("--parent");r.add_argument("--status",default="ACTIVE");r.add_argument("--evidence",default="L1_SOURCE")
 a=sp.add_parser("audit");a.add_argument("root")
 f=sp.add_parser("freeze");f.add_argument("--out",default="./registry/release-manifest.json")
 x=ap.parse_args();db=Path(x.db);db.parent.mkdir(parents=True,exist_ok=True)
 if x.cmd=="register":
  p=Path(x.source).resolve();rec={"registry":"NEXUS_COMMAND_REGISTRY","schema":"2.0","command_id":x.id,"name":x.name,"version":x.version,"type":x.type,"parent":x.parent,"status":x.status,"evidence_level":x.evidence,"source":str(p),"sha256":digest(p),"size":p.stat().st_size,"created_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"copyright":COPYRIGHT,"project":PROJECT,"series":SERIES,"ip_id":IP_ID}
  with db.open("a") as h:h.write(json.dumps(rec,sort_keys=True)+"\n")
  print(json.dumps(rec,indent=2))
 elif x.cmd=="audit":
  known={z.get("sha256") for z in records(db)}
  for p in Path(x.root).rglob("*"):
   if p.is_file() and p.suffix in {".py",".sh",".js",".ts",".html",".css"} and digest(p) not in known:print("UNREGISTERED",p,digest(p))
 else:
  rs=records(db);Path(x.out).parent.mkdir(parents=True,exist_ok=True);Path(x.out).write_text(json.dumps({"schema":"nexus.release-manifest.v2","generated_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"copyright":COPYRIGHT,"project":PROJECT,"series":SERIES,"ip_id":IP_ID,"record_count":len(rs),"records":rs},indent=2,sort_keys=True))
if __name__=="__main__":main()
