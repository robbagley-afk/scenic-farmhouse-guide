"""Build the four publicly shareable Scenic Farmhouse guest guide pages."""
from pathlib import Path
from html import escape
from urllib.parse import urlencode
import json
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
site = root / 'docs'
units = json.loads((root / 'units.json').read_text())
recommendations = json.loads((root / 'recommendations.json').read_text())
parks = json.loads((root / 'parks.json').read_text())
groups = [('Nearby', 'nearby', 'Close to the apartment'), ('Dining', 'dining', 'Restaurants and treats'), ('Salt Lake City', 'salt-lake-city', 'Downtown and beyond'), ('Outdoors', 'outdoors', 'Trails and parks'), ('Skiing', 'skiing', 'Mountain resorts'), ('Worship', 'worship', 'Nearby faith communities')]

def esc(value):
    return escape(str(value), quote=True)

def shell(title, subtitle, description, prefix, body, nav=''):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{esc(description)}"><title>{esc(title)} | Scenic Farmhouse</title><link rel="icon" href="{prefix}favicon.ico" sizes="any"><link rel="stylesheet" href="{prefix}assets/guide.css"></head>
<body><header><div class="container hero"><div class="brand">Scenic Farmhouse · Riverton, Utah</div><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div></header>{nav}<main class="container main">{body}</main><footer><div class="container"><p>Scenic Farmhouse guest guide</p><nav aria-label="Apartment guides">{''.join(f'<a href="{prefix}{slug}/">{esc(item["name"])}</a>' for slug,item in units.items())}</nav><p>Confirm current operating hours, tickets, road conditions and seasonal closures with each destination before visiting.</p></div></footer></body></html>'''

def cards_for(category):
    cards = []
    for item in recommendations:
        if item['category'] != category:
            continue
        cards.append(f'''<article class="card"><div class="area">{esc(item.get('area', 'Utah'))}</div><h3>{esc(item['name'])}</h3><p>{esc(item['description'])}</p><a href="{esc(item['url'])}" target="_blank" rel="noopener noreferrer">Visit website</a></article>''')
    return ''.join(cards)

def nav_bar():
    links = [('stay-help','Stay help'), ('wifi','Guest Wi-Fi'), ('farmhouse','Fresh farm eggs'), ('pets-parking','Pets and parking'), ('thermostat','Temperature'), ('national-parks','National parks')] + [(slug,category) for category,slug,_ in groups]
    return '<nav class="nav" aria-label="Guide sections"><div class="container">' + ''.join(f'<a href="#{slug}">{esc(name)}</a>' for slug,name in links) + '</div></nav>'

def national_parks(namesake):
    cards = []
    for slug in [namesake] + [slug for slug in parks if slug != namesake]:
        park = parks[slug]
        highlights = ''.join(f'<li>{esc(item)}</li>' for item in park['highlights'])
        directions = 'https://www.google.com/maps/dir/?' + urlencode({
            'api': 1, 'destination': park['destination'], 'travelmode': 'driving'
        })
        cards.append(f'''<article class="card park-card" id="park-{slug}">
<div class="area">{esc(park['drive'])} one way</div>
<h3>{esc(park['name'])}</h3>
<p>{esc(park['description'])}</p>
<h4>Highlights</h4><ul>{highlights}</ul>
<h4>Planning tips</h4><p>{esc(park['advice'])}</p>
<div class="park-links"><a href="{esc(park['url'])}" target="_blank" rel="noopener noreferrer">Official park guide</a><a href="{esc(directions)}" target="_blank" rel="noopener noreferrer">Driving directions</a></div>
</article>''')
    return f'''<section id="national-parks" class="section">
<div class="section-heading"><h2>Explore Utah's national parks</h2><span>Road trips from Scenic Farmhouse</span></div>
<p>Our four apartments are named for these spectacular parks. Each is several hours from Riverton, making an overnight trip a great way to enjoy the scenery without rushing. Driving times are approximate one-way estimates to the visitor centers in typical conditions. Allow extra time for traffic, stops, weather and roads inside the parks.</p>
<div class="cards park-cards">{''.join(cards)}</div>
<p class="tips">Before leaving, check the official park websites for entry fees, passes, permits and closures. Bring water, layers and offline maps, and check <a href="https://www.udottraffic.utah.gov/" target="_blank" rel="noopener noreferrer">Utah road conditions</a>.</p>
</section>'''

def unit_page(slug, unit):
    steps = ''.join(f'<li>{esc(step)}</li>' for step in unit['steps'])
    video = f'<a class="btn secondary" href="{esc(unit["video"])}" target="_blank" rel="noopener noreferrer">Watch the remote tutorial</a>' if 'video' in unit else ''
    heater = '<p>A space heater is available if needed.</p>' if slug == 'arches' else ''
    thermostat = f'''<section id="thermostat" class="section controls"><div class="controls-content"><h2>Temperature and comfort</h2><p>{esc(unit['summary'])}</p><div class="notice"><strong>{esc(unit['notice_title'])}</strong>{esc(unit['notice'])}</div><ol class="steps">{steps}</ol>{heater}<div class="help"><a class="btn" href="sms:+18018718371">Text your host</a>{video}</div></div></section>'''
    support = """<section id="stay-help" class="section controls"><div class="controls-content"><h2>Need help during your stay?</h2><p>Text Rob at <strong>(801) 871-8371</strong> with your apartment name and what you need.</p><p>Planning another stay? Save Rob’s contact, or email <a href="mailto:bookings@scenicfarmhouse.com">bookings@scenicfarmhouse.com</a>, to book direct next time.</p><div class="notice"><strong>Urgent matter?</strong>If you need immediate help and Rob has not responded, call him repeatedly or knock on the front door. For police, fire or medical emergencies, call 911.</div><div class="help"><a class="btn" href="sms:+18018718371">Text Rob</a><a class="btn secondary" href="tel:+18018718371">Call Rob</a></div></div></section>"""
    wifi = """<section id="wifi" class="section controls"><div class="controls-content"><h2>Guest Wi-Fi</h2><p>Connect to <strong>Scenic Farmhouse Guest</strong>. Find the password on the welcome sign in your apartment or in your private arrival instructions. If you need help connecting, text Rob.</p></div></section>"""
    farmhouse = """<section id="farmhouse" class="section controls"><div class="controls-content"><h2>Fresh farm eggs</h2><p>Enjoy a little farmhouse living during your stay! Our hens in the shared backyard lay eggs nearly year-round. When eggs are available, you are welcome to collect fresh eggs from the chicken coop's egg boxes or ask us if we have any available during your stay.</p></div></section>"""
    pets_parking = f'''<section id="pets-parking" class="section controls"><div class="controls-content"><h2>Pets and parking</h2><h3>Pets</h3><p>One pet is welcome per apartment. The Airbnb pet fee is $50 per pet. If you booked through another platform, please confirm the applicable pet fee with Rob.</p><p>Dogs must be leashed in the backyard because we sometimes have chickens out.</p><h3>Parking</h3><p>{esc(unit['parking'])}</p><div class="notice"><strong>No street parking without permission</strong>Please text Rob for permission before parking on the street.</div></div></section>'''
    sections = ''.join(f'<section id="{slug}" class="section"><div class="section-heading"><h2>{esc(category)}</h2><span>{esc(subtitle)}</span></div><div class="cards">{cards_for(category)}</div></section>' for category,slug,subtitle in groups)
    return shell(f'{unit["name"]} apartment guide','Welcome! Find help with your apartment and explore some of our favorite places around Riverton and the Salt Lake Valley.',f'Guest instructions and local recommendations for the {unit["name"]} apartment.','../',support + wifi + farmhouse + pets_parking + thermostat + national_parks(slug) + sections,nav_bar())

for slug, unit in units.items():
    directory = site / slug
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'index.html').write_text(unit_page(slug, unit), encoding='utf-8')

home = '<div class="section-heading"><h2>Choose your apartment</h2></div><div class="unit-list">' + ''.join(f'<a class="unit-link" href="{slug}/">{esc(unit["name"])} apartment guide</a>' for slug,unit in units.items()) + '</div>'
(site / 'index.html').write_text(shell('Your apartment guide','Choose your apartment for temperature instructions and nearby places to explore.','Scenic Farmhouse guest information for four Riverton apartments.','./',home), encoding='utf-8')
(site / '.nojekyll').touch()
img = Image.new('RGBA',(64,64),'#164c42'); draw = ImageDraw.Draw(img)
draw.polygon([(7,44),(24,15),(37,35),(45,22),(57,44)],fill='#f4e4cf')
draw.polygon([(21,20),(24,15),(29,25),(25,23)],fill='white')
img.save(site/'favicon.ico',sizes=[(16,16),(32,32),(48,48),(64,64)])
print(f'Built {len(units)} apartment pages and {len(recommendations)} attraction recommendations.')
