# Power availability screening | synthetic example

Target: **50 MW IT load**, 85% annual load factor, service by 2028-06-30.

Costs shown at the full target load, including for sites that cannot serve it. Not quotes or evidence of real capacity.

| Site | Readiness | Firm MW | Required MW | Max IT MW | Expected energization | Annual power cost | Missing evidence |
|---|---|---:|---:|---:|---|---:|---|
| Site Alpha | screen pass | 72.0 | 61.0 | 59.0 | 2028-04-01 | $36.21M | None in synthetic record |
| Site Echo | screen pass | 65.0 | 64.0 | 50.8 | 2028-06-01 | $37.62M | None in synthetic record |
| Site Bravo | conditional | 68.0 | 59.0 | 57.6 | 2028-01-15 | $26.75M | interconnection_study |
| Site Charlie | not ready | 48.0 | 57.5 | 41.7 | 2027-12-01 | $20.41M | None in synthetic record |
| Site Delta | not ready | 90.0 | 65.0 | 69.2 | 2029-03-01 | $22.40M | None in synthetic record |
| Site Foxtrot | not ready | 80.0 | 60.0 | 66.7 | Unknown | $24.35M | utility_capacity_letter, interconnection_study |

## Screening interpretation

- Advance Site Alpha to further diligence; it is the lowest modeled annual power cost among sites that pass the screening gates.
- Hold conditional sites for evidence verification before selection: Site Bravo.
- Site Charlie: firm MW shortfall. Do not treat the modeled tariff as deliverable capacity.
- Site Delta: energization after required date. Do not treat the modeled tariff as deliverable capacity.
- Site Foxtrot: energization date unknown, evidence incomplete. Do not treat the modeled tariff as deliverable capacity.

## Decision gates

Verify documented firm service, interconnection costs and milestones, actual tariff mechanics, land rights and permitting. A screen pass is not an approval or a guarantee of energization.
