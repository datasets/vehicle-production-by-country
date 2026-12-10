#!/usr/bin/env python3
"""Build data/*.csv from OICA's per-year tables archived in archive/raw (listed in archive/sources.json).

Rules
- For each (kind, vehicle type, year) the value comes from the LATEST OICA file that contains that year
  (OICA revises earlier years in each new release).
- Country rows and OICA's own regional rows and totals are kept in separate files. OICA's "double count"
  rows (vehicles built in one country from another's kits) are not kept; its totals already net them out.
- Values OICA marks N/A or Confidential are left out.
Needs: openpyxl, xlrd, pdftotext (poppler).
"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from oica_parse import parse_sheet, parse_pdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'archive', 'raw')

ISO3 = {
 'Algeria': 'DZA', 'Argentina': 'ARG', 'Australia': 'AUS', 'Austria': 'AUT', 'Azerbaijan': 'AZE', 'Bangladesh': 'BGD',
 'Belarus': 'BLR', 'Belgium': 'BEL', 'Botswana': 'BWA', 'Brazil': 'BRA', 'Bulgaria': 'BGR', 'Canada': 'CAN', 'Chile': 'CHL',
 'China': 'CHN', 'Colombia': 'COL', 'Croatia': 'HRV', 'Czechia': 'CZE', 'Denmark': 'DNK', 'Djibouti': 'DJI', 'Ecuador': 'ECU',
 'Egypt': 'EGY', 'Finland': 'FIN', 'France': 'FRA', 'Germany': 'DEU', 'Greece': 'GRC', 'Hong Kong': 'HKG', 'Hungary': 'HUN',
 'India': 'IND', 'Indonesia': 'IDN', 'Iran': 'IRN', 'Ireland': 'IRL', 'Israel': 'ISR', 'Italy': 'ITA', 'Japan': 'JPN',
 'Kazakhstan': 'KAZ', 'Kenya': 'KEN', 'Libya': 'LBY', 'Malaysia': 'MYS', 'Mexico': 'MEX', 'Morocco': 'MAR', 'Myanmar': 'MMR',
 'Netherlands': 'NLD', 'Nigeria': 'NGA', 'Norway': 'NOR', 'Pakistan': 'PAK', 'Peru': 'PER', 'Philippines': 'PHL', 'Poland': 'POL',
 'Portugal': 'PRT', 'Romania': 'ROU', 'Russia': 'RUS', 'Serbia': 'SRB', 'Slovakia': 'SVK', 'Slovenia': 'SVN',
 'South Africa': 'ZAF', 'South Korea': 'KOR', 'Spain': 'ESP', 'Sudan': 'SDN', 'Sweden': 'SWE', 'Switzerland': 'CHE',
 'Taiwan': 'TWN', 'Thailand': 'THA', 'Tunisia': 'TUN', 'Turkey': 'TUR', 'Ukraine': 'UKR', 'United Kingdom': 'GBR',
 'United States': 'USA', 'Uruguay': 'URY', 'Uzbekistan': 'UZB', 'Venezuela': 'VEN', 'Vietnam': 'VNM', 'Zambia': 'ZMB',
 'Zimbabwe': 'ZWE', 'Lithuania': 'LTU', 'Latvia': 'LVA', 'Estonia': 'EST', 'Luxembourg': 'LUX', 'Cyprus': 'CYP', 'Malta': 'MLT',
 'Iceland': 'ISL', 'Albania': 'ALB', 'Georgia': 'GEO', 'Armenia': 'ARM', 'Moldova': 'MDA', 'Bosnia And Herzegovina': 'BIH',
 'North Macedonia': 'MKD', 'Macedonia': 'MKD', 'New Zealand': 'NZL', 'Singapore': 'SGP', 'Saudi Arabia': 'SAU', 'Ghana': 'GHA',
 'Senegal': 'SEN', 'Cameroon': 'CMR', 'Angola': 'AGO', 'Ethiopia': 'ETH', 'Tanzania': 'TZA', 'Mozambique': 'MOZ', 'Namibia': 'NAM',
 'Costa Rica': 'CRI', 'Panama': 'PAN', 'Bolivia': 'BOL', 'Paraguay': 'PRY', 'Dominican Republic': 'DOM', 'Guatemala': 'GTM',
 'Cuba': 'CUB', 'Sri Lanka': 'LKA', 'Nepal': 'NPL', 'Uzbekistan ': 'UZB', 'Kyrgyzstan': 'KGZ', 'Turkmenistan': 'TKM',
 'Tajikistan': 'TJK', 'Mongolia': 'MNG', 'Cambodia': 'KHM', 'Laos': 'LAO', 'Qatar': 'QAT', 'Kuwait': 'KWT', 'Oman': 'OMN',
 'Jordan': 'JOR', 'Lebanon': 'LBN', 'Iraq': 'IRQ', 'Syria': 'SYR', 'United Arab Emirates': 'ARE', 'Puerto Rico': 'PRI',
 'Kosovo': 'XKX', 'Montenegro': 'MNE', 'Trinidad and Tobago': 'TTO', 'Jamaica': 'JAM', 'Honduras': 'HND', 'El Salvador': 'SLV',
 'Nicaragua': 'NIC', 'Mauritius': 'MUS', 'Bahamas': 'BHS', 'Bahrain': 'BHR', 'Belize': 'BLZ', 'Bosnia and Herzegovina': 'BIH', 'Brunei': 'BRN', 'Burkina Faso': 'BFA', 'Burundi': 'BDI', 'Gabon': 'GAB', 'Guadeloupe': 'GLP', 'Guyana': 'GUY', 'French Guiana': 'GUF', 'Liberia': 'LBR', 'Madagascar': 'MDG', 'Malawi': 'MWI', 'Martinique': 'MTQ', 'New Caledonia': 'NCL', 'Palestine': 'PSE', 'Reunion': 'REU', 'Tahiti': 'PYF', 'Uganda': 'UGA', 'Yemen': 'YEM', 'Democratic Republic of the Congo': 'COD', 'Ivory Coast': 'CIV', "Cote D'Ivoire": 'CIV', 'Libya ': 'LBY', 'Israel ': 'ISR',
}
ALIAS = {'AZERBAIDJAN': 'Azerbaijan', 'CZECH REPUBLIC': 'Czechia', 'DANEMARK': 'Denmark', 'HONG-KONG': 'Hong Kong',
         'SLOVAK REPUBLIC': 'Slovakia', 'USA': 'United States', 'UNITED STATES OF AMERICA': 'United States',
         'U.S.A.': 'United States', 'UK': 'United Kingdom', 'KOREA': 'South Korea', 'IVORY COAST': 'Ivory Coast', 'BOSNIA': 'Bosnia and Herzegovina', 'CAMBODGE': 'Cambodia', 'IRAK': 'Iraq', 'KIRGHIZISTAN': 'Kyrgyzstan',
         'MOLDAVIA': 'Moldova', 'TADJIKISTAN': 'Tajikistan', 'TUKMENISTAN': 'Turkmenistan', 'TRINIDAD': 'Trinidad and Tobago',
         'GUIANA': 'French Guiana', 'REUNION': 'Reunion', 'BURKINA': 'Burkina Faso', 'CONGO KINSHASA': 'Democratic Republic of the Congo'}
# base names (before any qualifier) that are regions, groups or bookkeeping rows, not countries
AGG_PREFIX = ('EUROPE', 'EUROPEAN UNION', 'EAST AND CENTRAL EUROPE', 'OTHER EUROPE', 'NAFTA', 'USMCA', 'SOUTH AMERICA', 'AMERICA',
              'ASIA-OCEANIA', 'ASIA', 'AFRICA', 'CIS', 'TOTAL', 'OTHERS', 'OTHER COUNTRIES', 'SUBSET', 'ALL COUNTRIES',
              'EU 2', 'EU 1', 'ASEAN', 'CENTRAL & SOUTH AMERICA', 'CENTRAL AND SOUTH AMERICA', 'RUSSIA, TURKEY', 'OCEANIA', 'MIDDLE EAST')
JUNK = ('ALL VEHICLES', 'CARS', 'LIGHT COMMERCIAL VEHICLES', 'COUNTRY', 'NATURE', 'UNITS', 'REGIONS/COUNTRIES', 'COMMERCIAL VEHICLES',
        'PASSENGER CARS', 'MOTOR VEHICLE', 'SOURCE', 'SOURCES', 'ESTIMATE', 'ESTIMATED FIGURES')


def split_label(label):
    """-> (kind, name, note): kind is country | area | skip."""
    l = re.sub(r'\s+', ' ', label.replace(' ', ' ')).strip()
    if re.match(r'(?i)double count', l): return 'skip', l, ''
    l = re.sub(r'^-\s*', '', l)
    if l.upper() in JUNK or re.match(r'(?i)^\d+ ', l): return 'skip', l, ''
    up = l.upper()
    if up.startswith(AGG_PREFIX) and not up.startswith(('AMERICAN', 'AUSTR')):
        # area: keep OICA's wording, minus footnote marks
        a = re.sub(r'\s*\(\d\)\s*$', '', l)
        if a.upper() == 'TOTAL': a = 'World total'
        elif a.upper() == 'TOTAL COUNTRIES SHOWN ONLY': return 'area', 'World total', 'total of the countries shown only'
        elif a.upper() in ('ALL COUNTRIES', 'ALL COUNTRIES/REGIONS'): a = 'World total'
        else:
            a = a.title()
            for k, v in (('Cis', 'CIS'), ('Nafta', 'NAFTA'), ('Usmca', 'USMCA'), ('Efta', 'EFTA'), ('Asean', 'ASEAN'), ('Oica', 'OICA'), ('Eu ', 'EU '), (' Uk', ' UK')):
                a = re.sub(r'\b%s\b' % re.escape(k.strip()), v.strip(), a)
        return 'area', a, ''
    # strip footnote marks like (1) (4 ) at the end
    l = re.sub(r'\s*\(\s*\d\s*\)\s*$', '', l)
    l = re.sub(r'(?<=[A-Za-z])[\d*]+$', '', l)
    m = re.match(r'^([A-Za-z\- \'.]+?)\s*(?:\*\*\*|---|,|\(|$)(.*)$', l)
    base, rest = (m.group(1).strip(), m.group(2)) if m else (l, '')
    note = re.sub(r'^[\s,*\-]+', '', rest.rstrip(' )')).strip()
    note = re.sub(r'\s+', ' ', re.sub(r'\*\*\*|---', ',', note)).strip(' ,')
    note = re.sub(r'^\(?\d\)?$', '', note)
    note = re.sub(r'^\d\)\s*,?\s*', '', note)
    name = ALIAS.get(base.upper(), base.title().replace(' Of ', ' of ').replace(' And ', ' and '))
    return 'country', name, note.lower()


def load_manifest():
    return json.load(open(os.path.join(ROOT, 'archive', 'sources.json')))


def parse(path):
    return parse_pdf(path) if path.lower().endswith('.pdf') else parse_sheet(path)


def collect(entries):
    """-> {(kind, vtype): {year: (maxyear_of_file, rows)}} choosing the latest file for each year."""
    best = {}
    for e in entries:
        p = os.path.join(RAW, e['file'])
        d = parse(p)
        top = max(d)
        for y, rows in d.items():
            key = (e['kind'], e['type'])
            cur = best.setdefault(key, {}).get(y)
            if cur is None or top > cur[0]:
                best[key][y] = (top, rows, e['file'])
    return best


MISSING = set()


def derive():
    """china-share.csv and top-producers-latest.csv, from the production files just written."""
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'production-by-country.csv'))))
    tot = {(r['year'], r['vehicle_type']): int(r['units']) for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'production-totals.csv'))) if r['area'] == 'World total'}
    years = sorted({int(r['year']) for r in rows})
    with open(os.path.join(ROOT, 'data', 'china-share.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['year', 'china_units', 'world_units', 'china_share_percent'])
        for y in years:
            c = [r for r in rows if r['year'] == str(y) and r['country'] == 'China' and r['vehicle_type'] == 'all_vehicles']
            if not c or (str(y), 'all_vehicles') not in tot: sys.exit('no China or world total for %d' % y)
            cu, wu = int(c[0]['units']), tot[(str(y), 'all_vehicles')]
            w.writerow([y, cu, wu, '%.1f' % (100.0 * cu / wu)])
    ly = years[-1]
    top = sorted([r for r in rows if r['year'] == str(ly) and r['vehicle_type'] == 'all_vehicles'], key=lambda r: -int(r['units']))[:10]
    wu = tot[(str(ly), 'all_vehicles')]
    with open(os.path.join(ROOT, 'data', 'top-producers-latest.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['year', 'rank', 'country', 'iso3', 'units', 'units_millions', 'share_of_world_percent', 'note'])
        for i, r in enumerate(top, 1):
            w.writerow([ly, i, r['country'], r['iso3'], r['units'], '%.1f' % (int(r['units']) / 1e6), '%.1f' % (100.0 * int(r['units']) / wu), r['note']])


def main():
    entries = load_manifest()
    best = collect(entries)
    country_rows, area_rows = [], []
    for (kind, vtype), years in sorted(best.items()):
        for y in sorted(years):
            top, rows, fname = years[y]
            seen = set()
            for label, v in rows:
                if not isinstance(v, float): continue
                k, name, note = split_label(label)
                if k == 'skip': continue
                if (k, name) in seen: continue  # first block wins
                seen.add((k, name))
                units = int(round(v))
                if k == 'country':
                    if name not in ISO3:
                        MISSING.add((name, label)); continue
                    country_rows.append((kind, y, name, ISO3[name], vtype, units, note, fname))
                else:
                    area_rows.append((kind, y, name, vtype, units, fname, note))
    if MISSING: sys.exit('no ISO3 for: %r' % sorted(MISSING))
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    for kind in ('production', 'sales'):
        rows = sorted([r for r in country_rows if r[0] == kind], key=lambda r: (r[1], r[2], r[4]))
        with open(os.path.join(ROOT, 'data', kind + '-by-country.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['year', 'country', 'iso3', 'vehicle_type', 'units', 'note'])
            for r in rows: w.writerow([r[1], r[2], r[3], r[4], r[5], r[6]])
        rows = sorted([r for r in area_rows if r[0] == kind], key=lambda r: (r[1], r[3], r[2]))
        with open(os.path.join(ROOT, 'data', kind + '-totals.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['year', 'area', 'vehicle_type', 'units', 'note'])
            for r in rows: w.writerow([r[1], r[2], r[3], r[4], r[6]])
    # source file per year, for the record
    with open(os.path.join(ROOT, 'archive', 'year-sources.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['kind', 'vehicle_type', 'year', 'file'])
        for (kind, vtype), years in sorted(best.items()):
            for y in sorted(years): w.writerow([kind, vtype, y, years[y][2]])
    print('countries', len(country_rows), 'areas', len(area_rows))
    derive()


if __name__ == '__main__':
    main()
