# Silver 02 — SUMO Lagos Mixed-Traffic Config

Traffic microsimulation configuration modeling a 260 m Lagos urban corridor with a **3.0 m kerbside automated test lane**, traffic-light crossing, scripted `danfo` kerbside occlusion stop, and realistic mixed Nigerian road users.

## Files

- `lagos_lane.nod.xml` — Corridor nodes (`n_west`, `n_stop_entry`, `n_crossing` signalized, `n_east`).
- `lagos_lane.edg.xml` — Bidirectional 2-lane carriageway (3.0 m lane 0, 3.3 m lane 1) plus 2.0 m pedestrian sidewalks.
- `lagos_mixed_traffic.rou.xml` — Vehicle classes, scripted Silver 02 trial run, kerbside `danfo` blocker, and 600 s mixed flows.

## Vehicle & Actor Classes

| `vType` ID | SUMO `vClass` | Dimensions (L × W × H) | Max Speed | Notes |
| --- | --- | --- | --- | --- |
| `silver02_trial` | `passenger` | 2.50 × 1.50 × 1.65 m | 10 km/h (2.78 m/s) | Automated test-lane cap |
| `silver02_manual` | `passenger` | 2.50 × 1.50 × 1.65 m | 45 km/h (12.50 m/s) | Manual mode A01 cap |
| `passenger_car` | `passenger` | 4.40 × 1.80 × 1.45 m | 50 km/h (13.89 m/s) | Standard saloon |
| `okada_motorcycle` | `motorcycle` | 2.05 × 0.78 × 1.20 m | 50 km/h (13.89 m/s) | Lane-filtering enabled |
| `danfo_minibus` | `bus` | 5.20 × 1.95 × 2.20 m | 40 km/h (11.11 m/s) | Kerbside stops / occlusion |
| `keke_tricycle` | `moped` (`rickshaw`) | 2.65 × 1.35 × 1.75 m | 40 km/h (11.11 m/s) | 3-wheel Keke NAPEP |
| `pedestrian` | `pedestrian` | 0.50 × 0.35 × 1.70 m | 5.2 km/h (1.45 m/s) | Sidewalk foot traffic |

## Build Network & Run

```bash
sudo apt-get update && sudo apt-get install -y sumo sumo-tools

# 1. Build network XML from nodes + edges
netconvert \
  --node-files=sim_external/sumo/lagos_lane.nod.xml \
  --edge-files=sim_external/sumo/lagos_lane.edg.xml \
  --output-file=sim_external/sumo/lagos_lane.net.xml \
  --crossings.guess=true

# 2. Run headless (with optional FCD trajectory export)
sumo \
  -n sim_external/sumo/lagos_lane.net.xml \
  -r sim_external/sumo/lagos_mixed_traffic.rou.xml \
  --lateral-resolution 0.4 \
  --end 120 \
  --fcd-output sim_external/sumo/lagos_fcd.xml

# 3. Or inspect interactively in GUI
sumo-gui \
  -n sim_external/sumo/lagos_lane.net.xml \
  -r sim_external/sumo/lagos_mixed_traffic.rou.xml \
  --lateral-resolution 0.4
```

> **Note:** `--lateral-resolution 0.4` activates SUMO's sublane model so `okada_motorcycle` and `keke_tricycle` actors perform realistic Lagos lateral weaving and filtering.

## XML Validation

```bash
python3 -c "
import xml.etree.ElementTree as ET
for f in ['lagos_lane.nod.xml', 'lagos_lane.edg.xml', 'lagos_mixed_traffic.rou.xml']:
    ET.parse('sim_external/sumo/' + f)
print('All SUMO XML files valid.')
"
```
