#!/usr/bin/env python3
"""Build static results pages from separately curated event documents."""
import html
import os
import shutil
import json
import pathlib
import re
import sys
from datetime import date

if len(sys.argv) < 3:
    raise SystemExit('Usage: build.py EVENT.json OUTPUT_DIRECTORY [MORE_EVENT.json ...]')
root = pathlib.Path(sys.argv[2])
events = [json.loads(pathlib.Path(p).read_text()) for p in [sys.argv[1], *sys.argv[3:]]]
H = lambda value: html.escape(str(value), quote=True)

def validate(event):
    required = {'slug', 'title', 'date', 'summary', 'venue', 'statistics', 'highlights', 'brackets', 'doubles', 'substituted_places'}
    if set(event) != required or not re.fullmatch(r'[a-z0-9-]+', event['slug']):
        raise ValueError('Invalid event fields or slug')
    date.fromisoformat(event['date'])
    if not isinstance(event['venue'], str) or not event['venue'].strip() or not isinstance(event['statistics'], list) or not all(isinstance(x, dict) and set(x) == {'value', 'label'} and all(isinstance(x[k], str) and x[k].strip() for k in ('value', 'label')) for x in event['statistics']):
        raise ValueError('Invalid venue or statistics')
    if not isinstance(event['substituted_places'], list) or len(set(event['substituted_places'])) != len(event['substituted_places']):
        raise ValueError('Invalid substituted places')
    if not event['brackets']:
        raise ValueError('Event must contain brackets')
    for bracket in event['brackets']:
        if set(bracket) != {'name', 'rounds'} or not bracket['rounds']:
            raise ValueError('Invalid bracket')
        for rnd in bracket['rounds']:
            if set(rnd) != {'name', 'matches'} or not rnd['matches']:
                raise ValueError('Invalid round')
            for match in rnd['matches']:
                if set(match) != {'players', 'winner', 'score', 'kind', 'note'} or match['kind'] not in ('played', 'bye', 'concession', 'administrative', 'score-unavailable'):
                    raise ValueError('Invalid match')
                if len(match['players']) not in (1, 2) or match['winner'] not in match['players']:
                    raise ValueError('Invalid players or winner')
                if match['kind'] == 'played' and (len(match['players']) != 2 or not match['score']):
                    raise ValueError('Played results require two players and a score')
                if match['kind'] != 'played' and match['score']:
                    raise ValueError('Only verified played scores may be displayed')
                if match['kind'] == 'bye' and len(match['players']) != 1:
                    raise ValueError('A bye must have one player')
        final = bracket['rounds'][-1]['matches']
        if len(final) != 1 or len(final[0]['players']) != 2:
            raise ValueError('Bracket needs a two-place final')
    seen = {p for b in event['brackets'] for r in b['rounds'] for m in r['matches'] for p in m['players']}
    if not set(event['substituted_places']) <= seen:
        raise ValueError('Substituted place missing from brackets')

for event in events:
    validate(event)
if len({e['slug'] for e in events}) != len(events):
    raise ValueError('Duplicate event slug')
events.sort(key=lambda e: (e['date'], e['slug']), reverse=True)
(root/'results').mkdir(parents=True, exist_ok=True)
(root/'results'/'archive.css').write_text(pathlib.Path(__file__).with_name('archive.css').read_text())
site = pathlib.Path(__file__).resolve().parents[2] / 'public-site'
shutil.copyfile(site/'styles-5ee37640.css', root/'results'/'homepage.css')
for asset in ('emblem.webp', 'fftt-fellowship-hero.webp'):
    shutil.copyfile(site/'assets'/asset, root/'results'/asset)
home_url = os.environ.get('FFTT_ARCHIVE_HOME_URL', 'https://fftt.clslifestyle.com/')

def pretty_date(value):
    d = date.fromisoformat(value)
    return f'{d.strftime("%B")} {d.day}, {d.year}'

def anchor(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

def shell(title, content, path, current=False):
    active = ' aria-current="page"' if current else ''
    path.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><meta name="robots" content="noindex,nofollow"><title>{H(title)} · FFTT</title><link rel="icon" href="/results/emblem.webp"><link rel="stylesheet" href="/results/homepage.css"><link rel="stylesheet" href="/results/archive.css"></head><body class="archive-page"><a class="skip-link" href="#main">Skip to main content</a><div class="site"><header class="site-header"><div class="header-inner"><a class="brand" href="{H(home_url)}" aria-label="Forging Fellowship Table Tennis Games home"><img class="brand-logo" src="/results/emblem.webp" alt="" width="52" height="52"><span class="brand-label"><span class="brand-kicker">FORGING FELLOWSHIP</span><strong>Table Tennis Games</strong></span></a><nav class="site-nav archive-nav" aria-label="Main navigation"><a class="nav-link" href="{H(home_url)}">Home</a><a class="nav-link archive-nav-current" href="/results/"{active}>Past Games &amp; Results</a><a class="nav-link" href="/app/spectator">Spectator View</a><a class="nav-link staff-link" href="https://fftt-staff.clslifestyle.com/app/staff" target="_blank" rel="noopener noreferrer" aria-label="Staff sign-in (opens in a new tab)">STAFF SIGN-IN</a></nav></div></header><div class="workspace"><main id="main" class="content archive-content" tabindex="-1">{content}</main><footer class="footer"><p>Forging Fellowship Table Tennis Games · Building community through fellowship</p><p class="developer-credit">Developed by Chris Smith</p></footer></div></div></body></html>''')

cards = ''.join(f'''<li><a class="event-card" href="/results/{H(e['slug'])}/"><span class="eyebrow">{H(pretty_date(e['date']))}</span><strong>{H(e['title'])}</strong><span>View results and highlights <span class="arrow" aria-hidden="true"></span></span></a></li>''' for e in events)
index = f'''<div class="archive-hero index-hero"><div class="hero-text"><p class="eyebrow">THE FFTT ARCHIVE</p><h1>Past Games &amp; Results</h1><p>Remember the matches, the moments, and the fellowship.</p></div><div class="hero-image" aria-hidden="true"></div></div><section aria-labelledby="events"><h2 id="events">Past events</h2><ul class="event-list">{cards}</ul></section>'''
shell('Past Games & Results', index, root/'results'/'index.html', True)
labels = {'played': 'Recorded score', 'bye': 'Bye · advances without a match', 'concession': 'Voluntary concession', 'administrative': 'Administrative result', 'score-unavailable': 'Accurate score unavailable'}
for e in events:
    out = root/'results'/e['slug']
    out.mkdir(parents=True, exist_ok=True)
    finals = []
    for b in e['brackets']:
        m = b['rounds'][-1]['matches'][0]
        finals.append(f'<article class="winner"><span class="winner-mark" aria-hidden="true"></span><span class="eyebrow">{H(b["name"])} champion</span><strong>{H(m["winner"])}</strong><span>Runner-up: {H(next(p for p in m["players"] if p != m["winner"]))}</span></article>')
    jumps = ''.join(f'<a href="#{H(anchor(b["name"]))}">{H(b["name"])}</a>' for b in e['brackets'])
    stats = ''.join(f'<div class="stat"><strong>{H(stat["value"])}</strong><span>{H(stat["label"])}</span></div>' for stat in e['statistics'])
    stats_section = f'<section class="statistics" aria-labelledby="statistics-title"><div class="statistics-heading"><p class="eyebrow">THE GAMES BY THE NUMBERS</p><h2 id="statistics-title">Tournament statistics</h2></div><div class="stats-list">{stats}</div></section>' if stats else ''
    content = f'''<div class="event-header"><a class="back" href="/results/">← All past games</a><div class="event-heading"><div><p class="eyebrow">FORGING FELLOWSHIP · RESULTS ARCHIVE</p><h1>{H(e['title'])}</h1><p class="event-meta"><time datetime="{H(e['date'])}">{H(pretty_date(e['date']))}</time><span aria-hidden="true"> · </span><span>{H(e['venue'])}</span></p></div><nav class="jump" aria-label="On this page">{jumps}<a href="#highlights">Highlights</a></nav></div></div><section class="champions" aria-label="Champions"><div class="winners">{''.join(finals)}</div></section>{stats_section}<section id="highlights"><p class="eyebrow">THE MOMENTS</p><h2>Tournament highlights</h2><div class="highlights">{''.join('<article class="highlight"><p>'+H(x)+'</p></article>' for x in e['highlights'])}</div><p class="note">{H(e['doubles'])}</p></section>'''

    if e['substituted_places']:
        names = ' and '.join(H(p) for p in e['substituted_places'])
        content += f'<section aria-labelledby="place-note"><h2 id="place-note">About the bracket places</h2><p class="note">The registered places for {names} were represented by unregistered substitutes. The exact rounds in which they played are not established. Bracket names and winners reflect the recorded places, not necessarily the individuals who played.</p></section>'
    for b in e['brackets']:
        content += f'<section id="{H(anchor(b["name"]))}"><p class="eyebrow">SINGLES BRACKET</p><h2>{H(b["name"])}</h2><p class="explain">Scores are listed in player order. Recorded winners and advancement are preserved; missing scores and concessions are labelled separately.</p><div class="rounds">'
        for rnd in b['rounds']:
            content += f'<section class="round"><h3>{H(rnd["name"])}</h3><ol class="matches">'
            for m in rnd['matches']:
                names = ''.join(f'<li><span>{H(p)}'+(' <span class="substitute">(registered place · substitute represented)</span>' if p in e['substituted_places'] else '')+'</span>'+(' <span class="win">Recorded winner</span>' if p == m['winner'] else '')+'</li>' for p in m['players'])
                content += f'<li class="match"><ul>{names}</ul><div class="result"><span>{H(labels[m["kind"]])}</span>'+(f'<strong>{H(m["score"])}</strong>' if m['score'] else '')+f'</div>'+(f'<p class="match-note">{H(m["note"])}</p>' if m['note'] else '')+'</li>'
            content += '</ol></section>'
        content += '</div></section>'
    shell(e['title'], content, out/'index.html')
print(f'Built {len(events)} event(s) under {root / "results"}')
