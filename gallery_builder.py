#!/usr/bin/env python3
"""
Flux vs Style Gallery Builder.
Scans the 'media/' directory for images and generates a dark-mode HTML gallery.
"""
# ------------------------------------------------------------------------------
# Author:      FNGarvin
# Date:        2026-01-09
# Description: Generates index.html to visualize the Flux vs Style experiments.
#              Features a lightbox with keyboard navigation.
# ------------------------------------------------------------------------------

import os
import glob

# --- CONFIGURATION ---

# Look for images inside the 'media' folder
IMAGE_DIR = "media"
IMAGE_EXTENSIONS = ['*.png', '*.jpg', '*.jpeg', '*.webp']
OUTPUT_FILE = "index.html"
GITHUB_URL = "https://github.com/FNGarvin/sd1.5-flux-hybrid"

# Specific display order for the top of the Favorites list.
FAVORITES_PRIORITY = [
    "Hattori",      # 1
    "Sugimori",     # 2
    "Moss",         # 3
    "Robbins",      # 4
    "Lichtenstein", # 5
    "Balivet",      # 6
    "Matisse",      # 7
    "Mizuno",       # 8
    "Haeckel"       # 9
]

# Define Tiers and the keywords to map filenames to them.
TIERS = {
    "Favorites": [
        "Hattori", "Sugimori", "Moss", "Trina Robbins", "Lichtenstein", 
        "Balivet", "Matisse", "Mizuno", "Haeckel",
        "Harper", "Erni", "Sage", "Mahfood", "Lisa Frank", "Glaser", 
        "Alex Grey", "Arthur Adams", "Camoin", "Dyer", "Friel", "Grant", 
        "Ojala", "Sargent", "Ackroyd", "Barson", "Zao Wou-Ki", 
        "Salvidore Dali", "Tarsila do Amaral-bw"
    ],
    "B-tier": [
        "Giger", "Chamberlain", "Maller", "Masereel", "Fujita", "Arcimboldo",
        "Jacklin", "LaChapelle", "Driscoll", "Gores", "Dillon", "Gallagher",
        "Manchess", "Denning", "Makart", "Duchamp-Villon", "do Amaral"
    ],
    "Poor": [
        "Monet", "Picasso", "Dubuffet", "Wain", "Walala", "Bilibin", "Conder",
        "Munch"
    ],
    "Mediocre / Uncategorized": [] 
}

# Tiers to exclude from the final HTML output.
HIDDEN_TIERS = ["Poor"]

HTML_HEADER = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SD1.5 -> Flux.2 Frankenflow</title>
    <style>
        :root {{ --bg: #121212; --card: #1e1e1e; --text: #e0e0e0; --accent: #bb86fc; }}
        body {{ font-family: sans-serif; background: var(--bg); color: var(--text); padding: 40px; margin: 0; }}
        header {{ text-align: center; margin-bottom: 60px; border-bottom: 1px solid #333; padding-bottom: 20px; }}
        h1 {{ margin: 0; font-size: 2.5rem; }}
        .subtitle {{ color: #888; margin-top: 10px; font-style: italic; }}
        .repo-link {{ display: inline-block; margin-top: 15px; color: var(--accent); text-decoration: none; border: 1px solid var(--accent); padding: 5px 15px; border-radius: 20px; transition: all 0.2s; }}
        .repo-link:hover {{ background: var(--accent); color: #000; }}
        .tier-section {{ margin-bottom: 80px; }}
        .tier-title {{ font-size: 1.8rem; color: var(--accent); border-left: 4px solid var(--accent); padding-left: 15px; margin-bottom: 20px; }}
        .gallery-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }}
        
        /* Card Styles */
        .card {{ background: var(--card); border-radius: 8px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.3); transition: transform 0.2s; }}
        .card:hover {{ transform: translateY(-5px); }}
        .card img {{ width: 100%; display: block; cursor: pointer; }}
        .card-info {{ padding: 15px; text-align: center; }}
        .artist {{ font-weight: bold; display: block; font-size: 1.1rem; }}

        /* Lightbox Styles */
        #lightbox {{
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.95);
            align-items: center;
            justify-content: center;
            flex-direction: column;
        }}
        #lightbox img {{
            max-width: 85%;
            max-height: 85vh;
            border: 2px solid #333;
            box-shadow: 0 0 20px rgba(0,0,0,0.8);
            z-index: 1001;
        }}
        #lightbox-caption {{
            margin-top: 15px;
            color: var(--text);
            font-size: 1.5rem;
            font-weight: bold;
        }}
        .close-btn {{
            position: absolute;
            top: 20px;
            right: 40px;
            color: #fff;
            font-size: 40px;
            font-weight: bold;
            cursor: pointer;
            z-index: 1002;
            padding: 10px;
        }}
        
        /* Nav Arrows */
        .nav-btn {{
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            color: #aaa;
            font-size: 60px;
            font-weight: bold;
            cursor: pointer;
            z-index: 1002;
            padding: 20px;
            user-select: none;
            transition: color 0.2s;
        }}
        .nav-btn:hover {{ color: var(--accent); }}
        .prev-btn {{ left: 20px; }}
        .next-btn {{ right: 20px; }}
        
    </style>
</head>
<body>
    <header>
        <h1>SD1.5 -> Flux.2 Frankenflow</h1>
        <p class="subtitle">A heavily stylized, abstract illustration of a dragonfly in the style of...</p>
        <a href="{GITHUB_URL}" class="repo-link">View Project on GitHub</a>
    </header>
"""

HTML_FOOTER = """
    <div id="lightbox">
        <span class="close-btn">&times;</span>
        
        <span class="nav-btn prev-btn">&#10094;</span>
        <span class="nav-btn next-btn">&#10095;</span>
        
        <img id="lightbox-img" src="" alt="">
        <div id="lightbox-caption"></div>
    </div>

    <script>
        // Select all gallery images
        const images = Array.from(document.querySelectorAll('.card img'));
        const lightbox = document.getElementById('lightbox');
        const lightboxImg = document.getElementById('lightbox-img');
        const caption = document.getElementById('lightbox-caption');
        const closeBtn = document.querySelector('.close-btn');
        const prevBtn = document.querySelector('.prev-btn');
        const nextBtn = document.querySelector('.next-btn');
        
        let currentIndex = 0;

        // Open Lightbox
        function openLightbox(index) {
            currentIndex = index;
            updateImage();
            lightbox.style.display = 'flex';
        }

        // Close Lightbox
        function closeLightbox() {
            lightbox.style.display = 'none';
        }

        // Update Image Source
        function updateImage() {
            const img = images[currentIndex];
            lightboxImg.src = img.src;
            caption.textContent = img.alt;
        }

        // Navigation
        function showNext() {
            currentIndex = (currentIndex + 1) % images.length;
            updateImage();
        }

        function showPrev() {
            currentIndex = (currentIndex - 1 + images.length) % images.length;
            updateImage();
        }

        // Event Listeners for Images
        images.forEach((img, index) => {
            img.addEventListener('click', () => openLightbox(index));
        });

        // Controls
        closeBtn.addEventListener('click', closeLightbox);
        
        prevBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            showPrev();
        });
        
        nextBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            showNext();
        });

        // Click background to close (ignore clicks on image or nav)
        lightbox.addEventListener('click', (e) => {
            if (e.target === lightbox) {
                closeLightbox();
            }
        });

        // Keyboard Navigation
        document.addEventListener('keydown', (e) => {
            if (lightbox.style.display === 'flex') {
                if (e.key === 'Escape') closeLightbox();
                if (e.key === 'ArrowRight') showNext();
                if (e.key === 'ArrowLeft') showPrev();
            }
        });
    </script>
</body>
</html>
"""

def generate_gallery():
    """
    Main logic to scan directories and build the HTML file.
    """
    # 1. Find all images in the media directory
    images = []
    for ext in IMAGE_EXTENSIONS:
        # Use glob to find files in media/ subdirectory
        images.extend(glob.glob(os.path.join(IMAGE_DIR, ext)))
    
    # 2. Sort images into tiers.
    sorted_content = {k: [] for k in TIERS.keys()}
    
    for img_path in images:
        # Get filename without path or extension for matching
        filename = os.path.basename(img_path)
        name_clean = os.path.splitext(filename)[0]
        
        # Skip potential utility files.
        if "preview" in name_clean.lower():
            continue
        
        matched = False
        
        # Check against keywords.
        for tier, keywords in TIERS.items():
            if tier == "Mediocre / Uncategorized":
                continue
            
            # Case-insensitive match.
            if any(k.lower() in name_clean.lower() for k in keywords):
                # Store tuple of (display_name, full_path)
                sorted_content[tier].append((name_clean, img_path))
                matched = True
                break
        
        if not matched:
            sorted_content["Mediocre / Uncategorized"].append((name_clean, img_path))

    # 3. Build HTML.
    html_out = HTML_HEADER
    
    for tier, items in sorted_content.items():
        # Skip empty tiers or explicitly hidden tiers.
        if not items or tier in HIDDEN_TIERS:
            continue
        
        html_out += f'<div class="tier-section"><div class="tier-title">{tier}</div><div class="gallery-grid">'
        
        # Custom Sorting Logic.
        if tier == "Favorites":
            priority_items = []
            regular_items = []
            
            # Helper to find priority index.
            def get_priority_index(artist_name):
                for idx, keyword in enumerate(FAVORITES_PRIORITY):
                    if keyword.lower() in artist_name.lower():
                        return idx
                return 999

            for item in items:
                artist, _ = item
                idx = get_priority_index(artist)
                if idx != 999:
                    priority_items.append((idx, item))
                else:
                    regular_items.append(item)
            
            # Sort priority by index, regular alphabetically.
            priority_items.sort(key=lambda x: x[0])
            regular_items.sort(key=lambda x: x[0])
            
            # Flatten priority list back to just items.
            final_items = [p[1] for p in priority_items] + regular_items
            items = final_items
        else:
            # Default alphabetical sort for other tiers.
            items.sort(key=lambda x: x[0])
        
        for artist, filepath in items:
            # Ensure path uses forward slashes for HTML compatibility
            web_path = filepath.replace(os.sep, '/')
            
            html_out += f"""
            <div class="card">
                <img src="{web_path}" alt="{artist}" loading="lazy">
                <div class="card-info">
                    <span class="artist">{artist}</span>
                </div>
            </div>
            """
        html_out += "</div></div>"

    html_out += HTML_FOOTER

    # 4. Save.
    try:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(html_out)
        print(f"Success!  Gallery generated with {len(images)} images found.")
        print(f"Output saved to: {OUTPUT_FILE}")
        print(f"Excluded tiers: {HIDDEN_TIERS}")
    except IOError as e:
        print(f"Error writing file:  {e}")

if __name__ == "__main__":
    generate_gallery()

# EOF

