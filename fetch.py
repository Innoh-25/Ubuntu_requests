import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URL from user
    url = input("Please enter the image URL: ").strip()
    
    # Handle multiple URLs separated by commas
    urls = [u.strip() for u in url.split(',') if u.strip()]
    
    successful_downloads = 0
    
    for url in urls:
        try:
            # Validate URL format
            if not url.startswith(('http://', 'https://')):
                print(f"✗ Invalid URL format: {url}")
                continue
                
            # Create directory if it doesn't exist
            os.makedirs("Fetched_Images", exist_ok=True)
            
            # Set headers to mimic a browser request
            headers = {
                'User-Agent': 'Ubuntu_Image_Fetcher/1.0 (Community Image Collection Tool)'
            }
            
            # Fetch the image with timeout and headers
            response = requests.get(url, headers=headers, timeout=15, stream=True)
            response.raise_for_status()  # Raise exception for bad status codes
            
            # Check content type to ensure it's an image
            content_type = response.headers.get('content-type', '')
            if not content_type.startswith('image/'):
                print(f"✗ URL does not point to an image: {url}")
                continue
                
            # Extract filename from URL or generate one
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            if not filename or '.' not in filename:
                # Generate filename based on content type
                extension = content_type.split('/')[-1]
                if extension == 'jpeg':
                    extension = 'jpg'
                filename = f"downloaded_image.{extension}"
            
            # Create filepath
            filepath = os.path.join("Fetched_Images", filename)
            
            # Check for duplicates by content hash
            content = response.content
            file_hash = hashlib.md5(content).hexdigest()
            
            # Check if image with same content already exists
            if check_duplicate_image(content):
                print(f"✗ Image already exists: {filename}")
                continue
                
            # Save the image
            with open(filepath, 'wb') as f:
                f.write(content)
                
            # Save hash to prevent future duplicates
            save_image_hash(file_hash)
            
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            successful_downloads += 1
            
        except requests.exceptions.Timeout:
            print(f"✗ Connection timed out: {url}")
        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP error: {e} for URL: {url}")
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e} for URL: {url}")
        except Exception as e:
            print(f"✗ An error occurred: {e} for URL: {url}")
    
    if successful_downloads > 0:
        print(f"\nSuccessfully downloaded {successful_downloads} image(s).")
        print("Connection strengthened. Community enriched.")
    else:
        print("\nNo images were downloaded.")

def check_duplicate_image(content):
    """Check if an image with the same content already exists"""
    # Create hashes directory if it doesn't exist
    os.makedirs("Image_Hashes", exist_ok=True)
    hash_file = os.path.join("Image_Hashes", "downloaded_hashes.txt")
    
    # Calculate hash of new content
    new_hash = hashlib.md5(content).hexdigest()
    
    # Check if hash already exists
    if os.path.exists(hash_file):
        with open(hash_file, 'r') as f:
            existing_hashes = f.read().splitlines()
        if new_hash in existing_hashes:
            return True
    
    return False

def save_image_hash(file_hash):
    """Save the hash of a downloaded image to prevent duplicates"""
    os.makedirs("Image_Hashes", exist_ok=True)
    hash_file = os.path.join("Image_Hashes", "downloaded_hashes.txt")
    
    with open(hash_file, 'a') as f:
        f.write(file_hash + '\n')

if __name__ == "__main__":
    main()