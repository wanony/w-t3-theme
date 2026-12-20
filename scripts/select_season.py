#!/usr/bin/env python3
"""Choose a meteorological season using the local calendar, then set it in T3."""
import argparse
from datetime import date
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
IDS = {"winter":"w-winter-demo","spring":"w-spring","summer":"w-summer","autumn":"w-autumn"}


def pick_season(month: int, hemisphere: str = "north") -> str:
    if not 1 <= month <= 12 or hemisphere not in ("north", "south"):
        raise ValueError("Invalid month or hemisphere")
    month = (month + 5) % 12 + 1 if hemisphere == "south" else month
    return ("winter","spring","summer","autumn")[month % 12 // 3]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--season",choices=IDS)
    p.add_argument("--hemisphere",choices=("north","south"),default="north")
    p.add_argument("--date",type=date.fromisoformat,default=date.today())
    p.add_argument("--print-only",action="store_true",help="Print the ID without making any changes")
    p.add_argument("--if-managed",action="store_true",help="Only switch when a W theme is already active. For optional scheduling.")
    p.add_argument("--t3-home",type=Path,default=Path.home()/".t3")
    p.add_argument("--t3-bin",default="t3")
    args=p.parse_args()
    tid=IDS[args.season or pick_season(args.date.month,args.hemisphere)]
    if args.print_only:
        print(tid)
        return
    cmd=[args.t3_bin,"theme"]
    if args.if_managed:
        show=subprocess.check_output([*cmd,"show","--base-dir",str(args.t3_home)],text=True)
        match=re.search(r'^Environment theme: "([^"]+)"',show,re.M)
        if not match or match[1] not in IDS.values() or match[1]==tid:
            return
    source=ROOT/"themes"/f"{tid}.webp"
    dest=args.t3_home/"userdata"/"themes"/source.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists() or dest.read_bytes()!=source.read_bytes():
        shutil.copyfile(source,dest)
    subprocess.run([*cmd,"set","--base-dir",str(args.t3_home),str(source.with_suffix(".json"))],check=True)

if __name__=="__main__":
    main()
