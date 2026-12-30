"""Evidence-based screening. These labels never read review files."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dronelife_crawler import clean_html_to_text

DIRECT = re.compile(
    r"\b(?:traffic (?:accidents?|crash(?:es)?|violations?|enforcement|patrol|snarls?|tickets?|stops?|collisions?|police patrols?|incident response|incidents?|constables?|fatalities)"
    r"|(?:road|auto|automobile|car|multi vehicle|vehicle|vehicular|motorcycle|highway) (?:accidents?|crash(?:es)?|collisions?)"
    r"|(?:monitor(?:ing)?|manag(?:e|ing)|analy[sz](?:e|ing)|observ(?:e|ing)|studying|directing) (?:the )?traffic(?: patterns?| flow| conditions)?"
    r"|(?:urban|road|vehicular|ground) traffic (?:management|patterns?|monitoring|flow|control)"
    r"|traffic (?:monitoring|surveillance|flow|counts?|studies|camera|control personnel)"
    r"|(?:help(?:ing)? drivers find the quickest route|(?:trucks?|drivers?) avoid backups|lane closures?|blocked roads|livestream as a remote traffic camera)"
    r"|drone linked traffic lights?|highway monitoring|highway will reopen|traffic control(?! (?:system|tower|center|centre|unit|management|service|personnel))|traffic conditions|illegally parked cars|assist motorists|vehicle pursuits?|dangerous drivers?|road users|road safety|roadkill"
    r"|(?:fatal |police )?crash (?:scene|reconstruction|investigation)s?|collision reconstruction|accident (?:reconstruction|scene)s?"
    r"|(?:survey|assess|report|document|assessing) (?:the )?(?:road closures|road conditions|flooded roadways)|road closures?|traffic is getting choked)\b"
)
INFRA = re.compile(
    r"\b(?:highway (?:ramp|expansion|infrastructure|maintenance|construction|bridge|project|inspection)|"
    r"(?:road|roadway) (?:infrastructure|construction|survey|assessment|inspection|maintenance|damage|cracks?|mapping|repair)s?|"
    r"roads? and bridges?|bridge inspections?|(?:map(?:ping)?|survey(?:ing)?|inspect(?:ing)?) (?:a |the )?(?:roads?|highways?)|"
    r"orbital highway|turnpike|potholes?|flood prone intersection|highways safer)\b"
)
INDIRECT = re.compile(
    r"\b(?:traffic jams?|traffic congestion|(?:reduce|cut|avoid|bypass|relieve|ease) (?:road |ground |vehicle )?traffic|(?:road|urban|street) congestion|road traffic|traffic delays?|congested roads?|vehicular traffic|rush hour)\b"
)
LOG = re.compile(
    r"\b(?:drone (?:home |package |food |medical |cargo )?deliver(?:y|ies)|delivery drones?|cargo drones?|drone logistics|deliver(?:ed|ing|s)? (?:\w+ ){0,3}by drone|drone based deliver(?:y|ies)|drone freight|medical drone deliveries)\b"
)
AIR = re.compile(
    r"\b(?:utm|unmanned (?:aircraft |aircraft system )?traffic management|uas traffic management|urban air mobility|advanced air mobility|air taxis?|flying cars?|low altitude airspace monitoring)\b"
)
GROUND = re.compile(
    r"\b(?:cars?|roads?|roadway|intersection|drivers?|traffic accidents?|traffic incidents?|vehicular|highways?|skid|vehicle crash|traffic stops?|parking|patrol|motorists?|transportation|vehicles?|traffic collisions?|traffic flow|traffic enforcement|police|speeding|emergency responders|freeways?|roadkill|road safety|highways?|traffic camera|traffic surveillance|traffic violations?|traffic patrol|vehicle pursuits?)\b"
)
WEAK = re.compile(
    r"(?:accident scene|accident reconstruction|crash scene|crash investigation|crash reconstruction|collision reconstruction|traffic conditions|traffic monitoring|traffic flow|traffic surveillance|traffic camera|(?:monitor|manage|observe|direct|analyze|study)\w* (?:the )?traffic|traffic studies|traffic control|traffic control personnel)"
)
AIR_ONLY = re.compile(
    r"(?:\bair|\baerial|\bdrone|\baircraft|\buas|\bunmanned|\baviation|\bairspace|\bflight|\bmarine|\bmaritime|\bdata|\bnetwork) $"
)
ROLE = re.compile(
    r"\b(?:drone[s]?|uas|uavs?|aerial|quadcopter|fly|flying|photogrammetry|pilot|aeronautics|images?|footage|dfr|mapping)\b"
)
ROAD_HINT = re.compile(
    r"\b(?:traffic|accident|crash|collision|cars?|road\w*|highway\w*|bridge|turnpike|potholes?|vehicle|motorists?|drivers?|intersection|expressway)\b"
)


def screen(title, body):
    # Keep evidence in its original case. Hyphens occupy one character.
    found = {}
    for label, source in (("title", title), ("body", body)):
        t = re.sub(r"[-‑–—_/]", " ", source.lower())

        def record(kind, match):
            start, end = match.span()
            found.setdefault(
                kind, label + " / " + source[max(0, start - 58) : end + 68].strip()
            )

        for kind, pattern in (("logistics", LOG), ("air", AIR)):
            if kind not in found and (match := pattern.search(t)):
                record(kind, match)
        if not ROAD_HINT.search(t):
            continue
        for kind, pattern in (
            ("infrastructure", INFRA),
            ("indirect", INDIRECT),
            ("direct", DIRECT),
        ):
            if kind in found:
                continue
            for match in pattern.finditer(t):
                i, j = match.span()
                before = t[max(0, i - 45) : i]
                near = t[max(0, i - 190) : j + 190]
                term = match.group()
                if AIR_ONLY.search(before) and not (
                    before.endswith("drone ") and "traffic monitoring" in term
                ):
                    continue
                if kind == "direct":
                    if term in (
                        "blocked roads",
                        "lane closure",
                        "lane closures",
                    ) and not re.search(
                        r"\b(?:pinpoint|monitor|avoid|remove the need|assess|identify|report|detect)\b[^.?!]{0,42}$",
                        before,
                    ):
                        continue
                    if re.search(
                        r"municipally operated traffic.camera|traffic collision program|ground based lidar|"
                        r"number of people killed|sense.and.avoid|highway safety record|"
                        r"traffic (?:stop|snarls) (?:yesterday|last year)|traffic monitoring on major highway routes|"
                        r"traffic (?:data|cameras?) (?:system|feed)|aerial traffic management",
                        near,
                    ):
                        continue
                    if (
                        term
                        in (
                            "traffic flow",
                            "traffic control",
                            "traffic camera",
                        )
                        and "crowd control" not in near
                        and not GROUND.search(
                            t[max(0, i - 250) : i] + " " + t[j : j + 250]
                        )
                    ):
                        continue
                    if re.search(
                        r"aircraft (?:accident|crash)|plane crash|helicopter crash|airplane|drone crash|crash land|crashed drone|traffic management system|medical helicopter|drive thru|filming the scene|arrested while filming|drone usage ban|prohibit.{0,65}traffic enforcement",
                        near,
                    ):
                        continue
                    if re.search(
                        r"traffic management for|uss could|air navigation|bvlos operations at scale|weather problems|deputy following|vehicle traffic management|winter road closures|infrastructure disruptions|accidents –|ground based lidar|traffic control during presentations|traffic for operators|unmanned aerial vehicle traffic|flight traffic|airspace management|collision avoidance|traffic counts and speed zones|streetlights|aircraft traffic|off road accidents|risk of road accidents|prevent \d+ road accidents|reduce traffic accidents|(?:number|rate) of (?:car|automobile)|people per year|drunk driving traffic stop|arrested a drone|mortality rate|robot taxi|highway in the sky|agency from using|authorities from using|airport traffic",
                        near,
                    ):
                        continue
                    if term.startswith(
                        ("road closure", "traffic stop", "traffic count", "road user")
                    ) and not re.search(
                        "report|monitor|flight|response|enforcement|patrol|police|scene|mapping|footage|responder|traffic stop[s]? (?:or|and)",
                        near,
                    ):
                        continue
                    if term.startswith(
                        (
                            "accident scene",
                            "accident reconstruction",
                            "collision reconstruction",
                            "crash scene",
                            "crash reconstruction",
                            "crash investigation",
                        )
                    ) and not re.search(
                        r"\b(?:roads?|auto|cars?|motorists?|traffic accident|skid|highway|vehicle|vehicular|drivers?|motorcycle|interstate|street)\b",
                        near,
                    ):
                        continue
                    if WEAK.search(term):
                        if re.search(
                            "air traffic control|unmanned traffic management|traffic management system for uav|uas id & tracking",
                            title.lower() + " " + body[:600].lower(),
                        ):
                            continue
                        nearby = t[max(0, i - 300) : i] + " " + t[j : j + 300]
                        if not GROUND.search(nearby) and not re.search(
                            r"traffic monitoring|traffic camera|traffic surveillance|parking|congestion|constables|traffic management; accident|traffic flow|festival",
                            near,
                        ):
                            continue
                        if re.search(
                            r"air traffic|airspace traffic|traffic of drones|customer traffic|traffic management system|air navigation|airspace|unmanned traffic|uas traffic|aviation traffic|air traffic|uav traffic|utm\b|air route|airport|control tower|traffic conditions. amazon|traffic control (?:services?|system|tower)|flight control",
                            near,
                        ):
                            continue
                    if term.startswith("traffic control") and not re.search(
                        "police|campus|public safety|law enforcement|vehicular|congested|road traffic",
                        near,
                    ):
                        continue

                    if (
                        label == "body"
                        and not ROLE.search(t[max(0, i - 460) : j + 460])
                        and not ROLE.search(title.lower())
                    ):
                        continue
                if kind == "infrastructure" and re.search(
                    "mosquitos|mosquitoes|lack of road infrastructure", near
                ):
                    continue
                record(kind, match)
                break
    return tuple(
        found.get(k, "")
        for k in ("direct", "infrastructure", "indirect", "air", "logistics")
    )


def read_posts(path, metric_posts):
    rows = {}
    bodies = {}
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            obj = json.loads(line)
            if "_meta" in obj:
                continue
            p = obj["post"]
            k = str(p["id"])
            if k in rows:
                raise ValueError("Repeated post " + k)
            body = clean_html_to_text(p["content_rendered"], strip_related_footer=True)
            title = clean_html_to_text(p["title_rendered"])
            rows[k] = screen(title, body)
            if k in metric_posts:
                bodies[k] = body
    return rows, bodies
