"""Illustrative power and commercial readiness screening for data centre sites."""
import argparse
import csv
import json
from datetime import date
from pathlib import Path

HOURS_PER_YEAR = 8760
REQUIRED_EVIDENCE = ('utility_capacity_letter', 'interconnection_study', 'tariff_quote', 'site_control')

def evaluate(site, project):
    target = project['target_it_mw']
    load_factor = project['annual_load_factor']
    pue = site['pue']
    power = site['firm_service_mw']
    if target <= 0 or not 0 < load_factor <= 1 or pue < 1 or power < 0:
        raise ValueError('Invalid IT load, load factor, PUE or firm service')
    if min(site['energy_usd_per_mwh'],site['demand_usd_per_kw_month']) < 0:
        raise ValueError('Tariffs must be nonnegative')
    if not site.get('id'):
        raise ValueError('Site ID required')
    target_date = date.fromisoformat(project['required_service_date'])
    service_date = date.fromisoformat(site['expected_service_date']) if site.get('expected_service_date') else None
    required_facility_mw = target * pue
    max_it_mw = power / pue
    gap = max(0, required_facility_mw-power)
    headroom = power-required_facility_mw
    # Compare all sites on the same target IT load, not on unequal delivered capacity.
    annual_mwh = required_facility_mw * HOURS_PER_YEAR * load_factor
    energy_cost = annual_mwh * site['energy_usd_per_mwh']
    # Simplified demand tariff assumes full peak draw billed each month.
    demand_cost = required_facility_mw * 1000 * site['demand_usd_per_kw_month'] * 12
    annual_cost = energy_cost+demand_cost
    missing = [key for key in REQUIRED_EVIDENCE if not site['evidence'].get(key)]
    date_gap = (service_date-target_date).days if service_date else None
    flags = []
    if gap > 1e-9:
        flags.append('firm MW shortfall')
    if date_gap is None:
        flags.append('energization date unknown')
    elif date_gap > 0:
        flags.append('energization after required date')
    if missing:
        flags.append('evidence incomplete')
    status = 'not ready' if gap > 1e-9 or date_gap is None or date_gap > 0 else 'conditional' if missing else 'screen pass'
    return dict(site_id=site['id'], site_name=site['name'], status=status,
                firm_facility_mw=power, target_it_mw=target, required_facility_mw=required_facility_mw,
                max_supported_it_mw=max_it_mw, facility_mw_shortfall=gap, facility_mw_headroom=headroom,
                pue=pue, expected_service_date=site.get('expected_service_date'), days_after_required=date_gap,
                annual_facility_mwh=annual_mwh, annual_energy_usd=energy_cost,
                annual_demand_usd=demand_cost, annual_power_cost_usd=annual_cost,
                blended_usd_per_facility_mwh=annual_cost/annual_mwh,
                missing_evidence=missing, flags=flags)

def screen(sites, project):
    if len({s['id'] for s in sites}) != len(sites):
        raise ValueError('Duplicate site IDs')
    rank = {'screen pass':0, 'conditional':1, 'not ready':2}
    results = [evaluate(site,project) for site in sites]
    return sorted(results,key=lambda r:(rank[r['status']],r['annual_power_cost_usd'],r['site_id']))

def sensitivity(sites, project):
    rows=[]
    for target in (25, 50, 75):
        for load_factor in (0.5, 0.75, 0.95):
            for s in sites:
                r=evaluate(s,{**project,'target_it_mw':target,'annual_load_factor':load_factor})
                rows.append(dict(site_id=s['id'],target_it_mw=target,load_factor=load_factor,
                                 status=r['status'],facility_mw_shortfall=r['facility_mw_shortfall'],
                                 annual_power_cost_usd=r['annual_power_cost_usd'],
                                 blended_usd_per_facility_mwh=r['blended_usd_per_facility_mwh']))
    return rows

def render(results, project):
    lines=['# Power availability screening | synthetic example','',
           f"Target: **{project['target_it_mw']} MW IT load**, {project['annual_load_factor']:.0%} annual load factor, service by {project['required_service_date']}.",'',
           'Costs shown at the full target load, including for sites that cannot serve it. Not quotes or evidence of real capacity.','',
           '| Site | Readiness | Firm MW | Required MW | Max IT MW | Expected energization | Annual power cost | Missing evidence |',
           '|---|---|---:|---:|---:|---|---:|---|']
    for r in results:
        lines.append(f"| {r['site_name']} | {r['status']} | {r['firm_facility_mw']:.1f} | {r['required_facility_mw']:.1f} | {r['max_supported_it_mw']:.1f} | {r['expected_service_date'] or 'Unknown'} | ${r['annual_power_cost_usd']/1e6:.2f}M | {', '.join(r['missing_evidence']) or 'None in synthetic record'} |")
    lines+=['','## Screening interpretation','']
    passed=[r for r in results if r['status']=='screen pass']
    conditional=[r for r in results if r['status']=='conditional']
    if passed:
        lines.append(f"- Advance {passed[0]['site_name']} to further diligence; it is the lowest modeled annual power cost among sites that pass the screening gates.")
    if conditional:
        lines.append('- Hold conditional sites for evidence verification before selection: '+', '.join(r['site_name'] for r in conditional)+'.')
    for r in results:
        if r['status']=='not ready':
            lines.append(f"- {r['site_name']}: {', '.join(r['flags'])}. Do not treat the modeled tariff as deliverable capacity.")
    lines+=['','## Decision gates','','Verify documented firm service, interconnection costs and milestones, actual tariff mechanics, land rights and permitting. A screen pass is not an approval or a guarantee of energization.']
    return '\n'.join(lines)+'\n'

def write_csv(path, rows):
    if not rows:
        return
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k:'; '.join(v) if isinstance(v,list) else v for k,v in row.items()})

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=Path('examples/sites.json'))
    p.add_argument('--out',type=Path,default=Path('examples/output'))
    args=p.parse_args()
    data=json.loads(args.input.read_text())
    results=screen(data['sites'],data['project'])
    args.out.mkdir(parents=True,exist_ok=True)
    write_csv(args.out/'site_screen.csv',results)
    write_csv(args.out/'load_sensitivity.csv',sensitivity(data['sites'],data['project']))
    (args.out/'screening_memo.md').write_text(render(results,data['project']))
    (args.out/'site_screen.json').write_text(json.dumps(results,indent=2)+'\n')
    print(f'Screened {len(results)} synthetic sites; output: {args.out}')

if __name__=='__main__':
    main()
