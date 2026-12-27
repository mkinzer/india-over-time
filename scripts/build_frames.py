"""Cuts data/frames.json at 1947. Usage: python build_frames.py <frames.json>  (safe to run twice)
The last frame reads the data as of 1946, because Cliopatria's 1947 rows already show the states after Partition."""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
d['note'] = ('No year zero: 25 BCE is followed by 1 CE. The map ends in 1947, on the eve of independence. '
             'That frame uses data_year 1946, because the 1947 rows in Cliopatria already show the states after Partition.')
d['frames'] = [f for f in d['frames'] if f['year'] < 1947] + [
    dict(year=1947, data_year=1946, label='1947', note='On the eve of independence', default_edge='line')]
d['key_moments']['items'] = [k for k in d['key_moments']['items'] if k['year'] <= 1947]
json.dump(d, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(d['frames']), 'frames,', len(d['key_moments']['items']), 'key moments')
