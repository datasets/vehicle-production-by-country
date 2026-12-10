#!/usr/bin/env python3
"""Print the headline figures quoted in README.md and the two views, recomputed from data/*.csv."""
import csv, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
share = list(csv.DictReader(open(os.path.join(D, 'china-share.csv'))))
top = list(csv.DictReader(open(os.path.join(D, 'top-producers-latest.csv'))))
first, last = share[0], share[-1]
print('China share: %s %s%% (%s of %s); %s %s%% (%s of %s)' % (first['year'], first['china_share_percent'], first['china_units'], first['world_units'], last['year'], last['china_share_percent'], last['china_units'], last['world_units']))
print('first year share passed 20%:', next(r['year'] for r in share if float(r['china_share_percent']) >= 20))
print('top 10 in %s:' % top[0]['year'], [(r['country'], r['units']) for r in top])
print('next five combined:', sum(int(r['units']) for r in top[1:6]))
by = {}
for r in csv.DictReader(open(os.path.join(D, 'production-totals.csv'))):
    if r['area'] == 'World total' and r['vehicle_type'] == 'all_vehicles': by[int(r['year'])] = int(r['units'])
print('world total by year (peak %d):' % max(by, key=by.get), {y: by[y] for y in sorted(by)[-9:]})
