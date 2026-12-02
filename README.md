# Grid Intelligence

A reproducible commercial screening model for prospective data centre power supply. It evaluates whether a site can meet a specified IT load and energization deadline before ranking the plausible options by modeled electricity cost.

**Cheap power is irrelevant if it cannot be delivered on time.**

All six example sites, utility rates, dates and evidence references are synthetic. No real infrastructure locations, physical assets or confidential utility data are included.

## Quick start

Python 3.8+; no third-party dependencies.

```sh
python3 grid_screen.py
python3 -m unittest -v
python3 grid_screen.py --input examples/sites.json --out examples/output
```

## Example: 50 MW IT campus

Assume 85% annual load factor and a required service date of June 30, 2028.

| Site | Screening status | Firm facility MW | Max IT MW | Annual power cost at target |
|---|---|---:|---:|---:|
| Alpha | Pass | 72 | 59.0 | $36.21M |
| Echo | Pass | 65 | 50.8 | $37.62M |
| Bravo | Conditional: missing study | 68 | 57.6 | $26.75M |
| Charlie | Capacity shortfall | 48 | 41.7 | $20.41M |
| Delta | Late energization | 90 | 69.2 | $22.40M |
| Foxtrot | Unknown energization | 80 | 66.7 | $24.35M |

The model advances Alpha for diligence because it passes the commercial gates. Bravo could be attractive at roughly $9.46M less per year if its interconnection evidence is verified and terms prove comparable. Charlie's modeled cost is the lowest, but it cannot serve the full target load under the assumed firm capacity. Its cost is therefore hypothetical, not an available offer.

Open the [generated screening memo](examples/output/screening_memo.md), [site comparison](examples/output/site_screen.csv), or [54-case sensitivity matrix](examples/output/load_sensitivity.csv).

## Methodology

| Metric | Calculation |
|---|---|
| Required facility power | Target IT MW × power usage effectiveness (PUE) |
| Maximum supported IT load | Firm service MW ÷ PUE |
| Annual facility energy | Required facility MW × 8,760 hours × annual load factor |
| Energy cost | Annual facility MWh × illustrative energy tariff |
| Demand cost | Required facility MW × 1,000 × monthly demand tariff × 12 |
| Blended rate | (Energy cost + demand cost) ÷ annual facility MWh |

The decision sequence is intentionally gated:

1. Does assumed firm service support the full modeled facility peak load?
2. Is the expected service date no later than the target date?
3. Are capacity, study, tariff and site-control references present?
4. Among sites passing those gates, which has the lowest modeled annual power cost?

Missing evidence results in conditional status; shortfalls, late or unknown energization result in not-ready status. These are screening classifications, not decisions to commit funds.

The sensitivity grid evaluates 25/50/75 MW IT load and 50/75/95% annual load factors across all six sites.

## Limits and further diligence

The tariff simplification assumes constant rates, full billed peak each month, and constant PUE. A transaction model should additionally address time-of-use and ratchets, taxes, power quality, redundancy, demand response, curtailment, grid upgrade contributions, capex, deposits, construction risk and financing. Power capacity and dates are unverified inputs, not utility commitments. Having a reference is not proof that its contents are adequate; an analyst must inspect the source documents.

The next iteration would add staged load delivery, tariff components and utility-document evidence provenance so each screening decision can be traced to verified commercial terms.

Built as an independent research prototype with AI-assisted development.
