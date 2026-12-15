"""Reproduce bundled public reference data; never replace app datasets."""
import csv
import hashlib
import io
import json
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.tools/source-review-provenance'
SOURCES = {
    'countries': ('datasets/geo-countries', '72f7d8069cbeef76757b3a49a1c38f8a7b5b5fd0', 'data/countries.geojson', '392a03db8aa3ba82c105852655620129b11182b95dfc34ef046827ea7d0e5b8c'),
    'airports': ('datasets/airport-codes', '0ebaf2a8ab955eb542f84b7b5960ecf563f64edc', 'data/airport-codes.csv', 'b13058a39d558e7787795436c8b0a3d3eb56c1d93dd48082dec960d31cc14cf4'),
}


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    report = {'checkedAt': datetime.now(timezone.utc).isoformat(), 'note': 'Reproducibility from a pinned upstream revision; this cannot reconstruct an unrecorded original download event.'}
    raw = {}
    for key, (repo, commit, path, expected) in SOURCES.items():
        url = f'https://raw.githubusercontent.com/{repo}/{commit}/{path}'
        cache = CACHE / Path(path).name
        data = cache.read_bytes() if cache.exists() else urllib.request.urlopen(url, timeout=60).read()
        digest = hashlib.sha256(data).hexdigest()
        if digest != expected:
            raise SystemExit(f'{key}: pinned source hash mismatch; no app data changed')
        if not cache.exists():
            cache.write_bytes(data)
        raw[key] = data
        report[key] = {'commit': commit, 'url': url, 'upstreamSHA256': digest, 'bytes': len(data)}
    bundled = (ROOT / 'public/data/countries.geojson').read_bytes()
    report['countries'].update(byteIdenticalToBundled=raw['countries'] == bundled, jsonEquivalentToBundled=json.loads(raw['countries']) == json.loads(bundled))
    local = json.loads((ROOT / 'public/data/airports.json').read_text(encoding='utf-8'))
    eligible = {}
    for row in csv.DictReader(io.StringIO(raw['airports'].decode('utf-8-sig'))):
        code = row['iata_code']
        if code and row['type'] in ('large_airport', 'medium_airport', 'small_airport'):
            if code in eligible:
                raise SystemExit(f'Duplicate upstream code {code}; investigate instead of silently choosing')
            eligible[code] = row
    missing = sorted(set(local) ^ set(eligible))
    mismatches = [code for code in local.keys() & eligible.keys() if any(local[code].get(k) != eligible[code][v] for k, v in [('name', 'name'), ('country', 'iso_country'), ('city', 'municipality')])]
    # This pinned CSV actually stores latitude first. Do not use current HEAD assumptions.
    inputs = {code: [float(v.strip()) for v in eligible[code]['coordinates'].split(',')] for code in local.keys() & eligible.keys()}
    script = "import tz from 'tz-lookup';import fs from 'node:fs';const x=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(Object.fromEntries(Object.entries(x).map(([k,v])=>[k,tz(...v)]))));"
    result = subprocess.run(['node', '--input-type=module', '-e', script], input=json.dumps(inputs), text=True, capture_output=True, cwd=ROOT, check=True)
    zones = json.loads(result.stdout)
    zone_mismatches = sorted(code for code in zones if zones[code] != local[code].get('timezone'))
    version = json.loads((ROOT / 'node_modules/tz-lookup/package.json').read_text(encoding='utf-8'))['version']
    report['airports'].update(bundledCodes=len(local), eligibleUpstreamCodes=len(eligible), missingCodes=missing, fieldMismatchCodes=sorted(mismatches), matchedFields=len(local)-len(mismatches)-len(set(local)-set(eligible)), historicalCoordinateOrder='latitude, longitude (verified from pinned CSV; also documented in current upstream README)', timezoneDerivedWith=f'tz-lookup@{version}', timezonesChecked=len(zones), timezoneMismatchCodes=zone_mismatches, fullReducedRecordReproducible=not (missing or mismatches or zone_mismatches) and version == '6.1.25')
    output = ROOT / 'store-readiness/qa/DATASET-PROVENANCE-2026-11-18.json'
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    passed = report['countries']['byteIdenticalToBundled'] and report['airports']['fullReducedRecordReproducible']
    print(json.dumps({'passed': passed, 'airportsCompared': len(zones), 'report': str(output)}))
    if not passed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
