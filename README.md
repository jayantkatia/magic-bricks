# MagicBricks Bangalore Projects Map

An interactive map visualization of MagicBricks real estate projects in Bangalore with accurate location mapping, hotspot clustering, and clickable links to project listings.

## Features

✅ **Interactive Map** — Leaflet.js-based responsive map centered on Bangalore  
✅ **Location Accuracy** — 2,068 scraped projects with latitude/longitude coordinates  
✅ **Hotspot Clustering** — Automatic marker clustering to visualize project density by area  
✅ **Search & Filters** — Filter by name, area, developer, price range, BHK, and unknown prices  
✅ **Sortable Directory** — Sort by default order, price, or project name  
✅ **Project Details** — Click any marker to view:
   - Project name & location
   - Price range
   - BHK specifications
   - Developer name
   - Direct link to MagicBricks listing  
✅ **Responsive Design** — Works on desktop and mobile browsers  
✅ **No Backend Needed** — Fully client-side; open the HTML file directly in a browser
✅ **iPad Bundle** — `magicbricks-bangalore-bundle.html` embeds project data for easy transfer

## Files

- **index.html** — Main interactive map application (open this in your browser)
- **projects.csv** — Project data (name, location, price, area, BHK, developer, coordinates, MagicBricks URL)
- **projects.json** — Normalized JSON copy of the CSV rows
- **projects_raw.json** — Raw MagicBricks API snapshot for debugging field/API changes
- **geocode_cache.json** — Locality coordinate cache used by the scraper
- **scraper.py** — Python stdlib scraper for MagicBricks project-card API
- **build_bundle.py** — Builds `magicbricks-bangalore-bundle.html` with embedded project data
- **magicbricks-bangalore-bundle.html** — Single HTML file for AirDrop/Files transfer to iPad

## Quick Start

### Option 1: Direct Browser Open
1. Open `index.html` directly in your web browser (Chrome, Firefox, Safari, Edge)
   - File → Open or drag-and-drop the file into the browser
   - Or double-click `index.html`

### Option 2: Local Server (Recommended)
Run a simple HTTP server:

**Python 3:**
```bash
cd /home/magic-bricks
python3 -m http.server 8000
# Then open: http://localhost:8000
```

### Option 3: iPad Transfer Bundle
Open or AirDrop `magicbricks-bangalore-bundle.html` to the iPad. It embeds the current project data, so it does not need `projects.csv` beside it. The map tiles, Leaflet libraries, and MagicBricks links still need internet access.

To rebuild the bundle after refreshing data:

```bash
python3 build_bundle.py
```

**Python 2:**
```bash
cd /home/magic-bricks
python -m SimpleHTTPServer 8000
# Then open: http://localhost:8000
```

**Node.js (http-server):**
```bash
npm install -g http-server
cd /home/magic-bricks
http-server
```

## How to Use

1. **View the Map** — The map loads centered on Bangalore (12.97°N, 77.59°E)
2. **Identify Hotspots** — Project clusters show areas with high density of new construction
3. **Click Markers** — Click any project pin to see:
   - All project details in a popup
   - "View on MagicBricks →" link (opens MagicBricks listing in new tab)
4. **Search Projects** — Use the sidebar search box to filter by project name, area, or developer
5. **Filter Projects** — Enter min/max price in lakhs, select BHK chips, choose whether to include unknown prices, and sort the list
6. **Navigate** — Use map controls to zoom, pan, and explore different areas

## Data

The CSV contains 2,068 real MagicBricks Bangalore projects scraped from the current MagicBricks new-project feed:
- **Locations**: Whitefield, Hoskote, Sarjapur Road, Thanisandra, Yelahanka, Electronic City, Gunjur, and more
- **Price Range**: Parsed from MagicBricks Lac/Cr ranges where available
- **BHK Options**: 1 BHK to 4+ BHK
- **Accuracy**: Coordinates use project-card coordinates when available, known Bangalore locality coordinates next, and Bangalore-center fallback for unmatched localities

### Why some prices are "Call for price"
MagicBricks frequently returns `showPriceRange: "Call For Price"` while also returning `minPriceDesc` and `maxPriceDesc` as `0`. Older output showed those rows as `₹0`. The app now treats those rows as unknown and displays `Call for price`; numeric price filters exclude them unless `Include unknown prices` is checked.

### Sample Projects
| Project | Location | Price | BHK |
|---------|----------|-------|-----|
| Peram Eco City | Hoskote | ₹2.49-2.91 Cr | 4 |
| Sumadhura Capitol | Whitefield | ₹2.60-3.53 Cr | 3 |
| JRC Wild Woods | Sarjapur Road | ₹2.10-3.57 Cr | 3 |
| Provident Botanico | Soukya Road | ₹92.9L-1.40Cr | 2 |

## Updating Projects

To refresh the project data from MagicBricks:

```bash
python3 scraper.py
```

This will:
1. Fetch the latest count from `https://www.magicbricks.com/mbproject/getProjectCount?city=3327`
2. Page through `https://www.magicbricks.com/mbproject/newProjectCards?pageNo=N&city=3327`
3. Normalize project name, location, price, area, BHK, developer, URL, project ID, and coordinates
4. Write `projects.csv`, `projects.json`, `projects_raw.json`, and `geocode_cache.json`
5. Refresh automatically when you reload the map

For a faster run that avoids online geocoding and uses only cached/local fallback coordinates:

```bash
python3 scraper.py --no-online-geocode
```

For scraper debugging:

```bash
python3 scraper.py --max-pages 2 --no-online-geocode --delay 0
```

## Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Mapping**: Leaflet.js (free, open-source)
- **Tiles**: OpenStreetMap
- **Clustering**: Leaflet.markerCluster plugin
- **Geocoding**: Nominatim API (free)
- **Data Format**: CSV (universal, easy to edit)

## Browser Support

- ✅ Chrome/Chromium (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Edge
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

## Troubleshooting

**Map doesn't load?**
- Check browser console for errors (F12 → Console tab)
- Ensure `projects.csv` is in the same directory as `index.html`
- Try a different browser

**Markers not visible?**
- Zoom in/out on the map
- Check that latitude/longitude values in CSV are valid numbers
- Look for marker clusters (they appear when zoomed out)

**Links not working?**
- Check your internet connection
- Ensure MagicBricks URLs are correct in the CSV

## Customization

### Change Map Center
Edit `index.html`, find this line:
```javascript
const bangalore = [12.9716, 77.5946];
```
Replace with your desired [latitude, longitude]

### Modify Colors
Edit the CSS section in `index.html`:
```css
#sidebar-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
```

### Add More Projects
Edit `projects.csv` and add rows following the same format:
```
Project Name,Location,Price,Area,BHK,Developer,MagicBricks_URL,latitude,longitude,project_id
```

## Notes

- All project links open in new tabs (rel="noopener noreferrer")
- No personal data is collected or stored
- Works offline once loaded (except real-time MagicBricks links)
- Map uses free/open-source components (no API keys required)

## License

This project uses:
- **Leaflet**: BSD 2-Clause License
- **OpenStreetMap**: ODbL License
- **Icons**: Font Awesome compatible

---

**Created**: June 2026  
**Purpose**: Interactive real estate project visualization  
**Data Source**: MagicBricks.com (Bangalore New Projects)
