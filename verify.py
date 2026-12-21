from pathlib import Path
from html.parser import HTMLParser
import json

root = Path(__file__).resolve().parent
site = root / 'docs'
units = json.loads((root / 'units.json').read_text())
recommendations = json.loads((root / 'recommendations.json').read_text())
parks = json.loads((root / 'parks.json').read_text())
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.cards, self.icons, self.references = set(), [], 0, [], []
        self.park_ids = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'a':
            self.links.append(attrs['href'])
        if tag == 'article' and attrs.get('class') == 'card':
            self.cards += 1
        if tag == 'article' and attrs.get('class') == 'card park-card':
            self.park_ids.append(attrs['id'])
        if tag == 'link':
            self.references.append(attrs['href'])
            if attrs.get('rel') == 'icon': self.icons.append(attrs['href'])

for slug, item in units.items():
    path = site / slug / 'index.html'
    html = path.read_text()
    parsed = Page(); parsed.feed(html)
    assert parsed.cards == len(recommendations), slug
    assert 'national-parks' in parsed.ids and '#national-parks' in parsed.links, slug
    assert parsed.park_ids[0] == f'park-{slug}', slug
    assert set(parsed.park_ids) == {f'park-{key}' for key in parks} and len(parsed.park_ids) == 4, slug
    assert all(park['url'] in parsed.links for park in parks.values()), slug
    assert sum(link.startswith('https://www.google.com/maps/dir/') for link in parsed.links) == 4, slug
    assert all(link[1:] in parsed.ids for link in parsed.links if link.startswith('#')), slug
    assert all((path.parent / ref).is_file() for ref in parsed.references), slug
    assert parsed.icons, slug
    assert ('AUTO mode' in html) == (slug in {'bryce-canyon','canyonlands'}), slug
    assert all(entry['url'].startswith('https://') and entry['url'] in parsed.links for entry in recommendations), slug
    assert all(credential not in html.lower() for credential in ['smartfarmhouse','wi-fi password','door code']), slug
    assert 'wifi' in parsed.ids and '#wifi' in parsed.links, slug
    assert 'Scenic Farmhouse Guest' in html and 'private arrival instructions' in html, slug
    assert ('A space heater is available if needed.' in html) == (slug == 'arches'), slug
    assert 'mailto:bookings@scenicfarmhouse.com' in parsed.links, slug
    assert 'bookings@scenicfarmhouse.com' in html and 'to book direct next time.' in html, slug
    assert 'farmhouse' in parsed.ids and '#farmhouse' in parsed.links, slug
    assert 'Our hens in the shared backyard lay eggs nearly year-round.' in html, slug
    assert 'When eggs are available, you are welcome to collect fresh eggs from the chicken coop' in html, slug
    assert 'or ask us if we have any available during your stay.' in html, slug
    assert 'pets-parking' in parsed.ids and '#pets-parking' in parsed.links, slug
    assert 'One pet is welcome per apartment.' in html, slug
    assert 'Airbnb pet fee is $50 per pet.' in html, slug
    assert 'Dogs must be leashed in the backyard' in html, slug
    assert 'No street parking without permission' in html, slug
    assert item['parking'] in html, slug
    assert 'viewport' in html
    print(f'{slug}: {parsed.cards} local cards and {len(parsed.park_ids)} national park cards, temperature, pet and parking instructions, navigation and assets verified')
