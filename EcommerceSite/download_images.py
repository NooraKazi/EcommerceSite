"""
Create placeholder images using PlaceHolder.com API or use local placeholder generation.
These are free, legal, and don't require API keys.
"""

import os
import requests
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import io

# Create directories
base_dir = Path(__file__).parent / "app" / "static" / "images"
categories_dir = base_dir / "categories"
products_dir = base_dir / "products"

categories_dir.mkdir(parents=True, exist_ok=True)
products_dir.mkdir(parents=True, exist_ok=True)

def download_placeholder_image(filename, width=800, height=800):
    """Download placeholder image from PlaceKitten or create one"""
    try:
        # Using PlaceKitten - free placeholder service
        url = f"https://placekitten.com/{width}/{height}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.content
    except:
        pass
    
    # Fallback: create a simple colored placeholder image
    colors = [
        (100, 150, 200),  # Blue
        (150, 100, 200),  # Purple
        (100, 200, 150),  # Green
        (200, 150, 100),  # Orange
        (200, 100, 150),  # Pink
        (150, 200, 100),  # Light Green
    ]
    
    color = colors[hash(filename) % len(colors)]
    img = Image.new('RGB', (width, height), color)
    
    # Add text
    draw = ImageDraw.Draw(img)
    text = filename.replace('.jpg', '').replace('-', ' ').title()
    
    # Try to use a default font, fallback to default
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    # Calculate text position
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    position = ((width - text_width) // 2, (height - text_height) // 2)
    
    # Draw white text
    draw.text(position, text, fill=(255, 255, 255), font=font)
    
    # Save to bytes
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    return img_byte_arr.getvalue()

# Category images
category_images = [
    "electronics.jpg",
    "clothing.jpg",
    "home-garden.jpg",
    "sports.jpg"
]

# Product images
product_images = [
    "headphones.jpg",
    "smartwatch.jpg",
    "webcam.jpg",
    "charger.jpg",
    "speaker.jpg",
    "usb-hub.jpg",
    "tshirt.jpg",
    "jeans.jpg",
    "jacket.jpg",
    "shoes.jpg",
    "sweater.jpg",
    "cap.jpg",
    "plants.jpg",
    "knife-set.jpg",
    "pillows.jpg",
    "tools.jpg",
    "lamp.jpg",
    "yoga-mat.jpg",
    "water-bottle.jpg",
    "backpack.jpg",
    "resistance-bands.jpg",
    "camping-chair.jpg"
]

print("Creating category images...")
for filename in category_images:
    output_path = categories_dir / filename
    if not output_path.exists():
        print(f"  Creating {filename}...", end=" ")
        try:
            image_data = download_placeholder_image(filename)
            with open(output_path, 'wb') as f:
                f.write(image_data)
            print("✅")
        except Exception as e:
            print(f"⚠️ Error: {e}")
    else:
        print(f"  {filename} already exists, skipping")

print("\nCreating product images...")
for filename in product_images:
    output_path = products_dir / filename
    if not output_path.exists():
        print(f"  Creating {filename}...", end=" ")
        try:
            image_data = download_placeholder_image(filename)
            with open(output_path, 'wb') as f:
                f.write(image_data)
            print("✅")
        except Exception as e:
            print(f"⚠️ Error: {e}")
    else:
        print(f"  {filename} already exists, skipping")

print("\n✨ Image creation complete!")
print(f"Categories: {len(list(categories_dir.glob('*.jpg')))} images")
print(f"Products: {len(list(products_dir.glob('*.jpg')))} images")
