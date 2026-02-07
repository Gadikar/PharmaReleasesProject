#!/usr/bin/env python3

import requests
import json
import xml.etree.ElementTree as ET
from datetime import datetime

#scrape AstraZeneca press releases using their JSON API
def scrape_astrazeneca_api():
    url = 'https://www.astrazeneca.com/content/astraz/media-centre/press-releases/_jcr_content/par/filternew.data.json'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Referer': 'https://www.astrazeneca.com/media-centre/press-releases.html'
    }
    
    print("Fetching AstraZeneca ")
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error: Status code {response.status_code}")
        return []
    
    data = response.json()
    releases = []
    
   
    for item in data:
        # Filter for 2026+ only
        year_obj = item.get('year', {})
        year = year_obj.get('id') if isinstance(year_obj, dict) else None
        
        if year and year == '2026':
            # Extract date in YYYY-MM-DD format
            date_str = item.get('dateTime', '')
            
            # Extract category from 'tag' field
            categories = []
            for tag in item.get('tag', []):
                if isinstance(tag, dict):
                    categories.append(tag.get('title', ''))
            
            release = {
                'company': 'AstraZeneca',
                'title': item.get('title', ''),
                'url': f"https://www.astrazeneca.com{item.get('link', '')}",
                'published_date': date_str,
                'year': int(year),
                'category': ', '.join(categories) if categories else 'Press Release'
            }
            releases.append(release)
    
    print(f"Found {len(releases)} AstraZeneca ")
    return releases
#scrape Novo Nordisk 
def scrape_novonordisk_api():
    url = 'https://www.novonordisk.com/bin/nncorp/news-search'
    
    params = {
        'searchtext': 'null',
        'start': '2026-01-01',
        'end': '2026-12-31',
        'newspath': '/content/dam/nncorp/global/en/news-and-media/content-fragments/news',
        'limit': 100,
        'currentresults': 0,
        'function': 'search',
        'language': 'all',
        'type': 'all',
        'disablesearchfromdb': 'false'
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/json'
    }
    
    print("Fetching Novo Nordisk")
    response = requests.get(url, params=params, headers=headers)
    
    if response.status_code != 200:
        print(f"Error: Status code {response.status_code}")
        return []
    
    data = response.json()
    releases = []
    
    for item in data.get('data', {}).get('resultBeanList', []):
        # Filter for "Press release" type only
        if item.get('type') == 'Press release':
            # Parse date from ISO format
            date_str = item.get('date', '')
            try:
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                normalized_date = dt.strftime('%Y-%m-%d')
                year = dt.year
            except:
                normalized_date = 'Unknown'
                year = 0
            

            pdf_link = item.get('pdfLink', '')
            url = pdf_link.replace('?pdf=1', '') if pdf_link else ''
            
            release = {
                'company': 'Novo Nordisk',
                'title': item.get('title', ''),
                'url': url,
                'published_date': normalized_date,
                'year': year,
                'category': item.get('type', 'Press Release')
            }
            releases.append(release)
    
    print(f"Found {len(releases)} Novo Nordisk ")
    return releases
#Scrape Merck press
def scrape_merck_api():
    base_url = 'https://www.merck.com/wp-json/wp/v2/news_item/'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    
    print("Fetching Merck ")
    releases = []
    page = 1
    
    while True:
        params = {
            'per_page': 50,
            'page': page,
            'tags': 289  
        }
        
        response = requests.get(base_url, params=params, headers=headers)
        
        if response.status_code != 200:
            break
        
        data = response.json()
        if not data:
            break
        
        found_2026 = False
        for item in data:
            date_str = item.get('date', '')
            
            # Only process 2026+ items
            if date_str.startswith('2026'):
                found_2026 = True
                
                # Parse date
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    normalized_date = dt.strftime('%Y-%m-%d')
                    year = dt.year
                except:
                    normalized_date = 'Unknown'
                    year = 0
                
                # Clean title (remove HTML entities)
                title = item.get('title', {}).get('rendered', '')
                title = title.replace('&#038;', '&').replace('&amp;', '&')
                
                release = {
                    'company': 'Merck',
                    'title': title,
                    'url': item.get('link', ''),
                    'published_date': normalized_date,
                    'year': year,
                    'category': 'Press Release'
                }
                releases.append(release)
        
        # Stop if no 2026 items found on this page
        if not found_2026:
            break
        
        page += 1
    
    print(f"Found {len(releases)} Merck releases")
    return releases
#scrape Johnson & Johnson
def scrape_jnj_rss():
    url = 'https://www.jnj.com/media-center/press-releases.rss'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    
    print("Fetching Johnson & Johnson press releases...")
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error: Status code {response.status_code}")
        return []
    
    releases = []
    tree = ET.fromstring(response.content)
    
    for item in tree.findall('.//item'):
        title_elem = item.find('title')
        link_elem = item.find('link')
        pub_date_elem = item.find('pubDate')
        
        if title_elem is None or link_elem is None or pub_date_elem is None:
            continue
        
        pub_date_str = pub_date_elem.text
        
        # Only process 2026+ items
        if '2026' in pub_date_str:
            try:
                dt = datetime.strptime(pub_date_str, '%a, %d %b %Y %H:%M:%S %Z')
                normalized_date = dt.strftime('%Y-%m-%d')
                year = dt.year
            except:
                normalized_date = 'Unknown'
                year = 0
            
            release = {
                'company': 'Johnson & Johnson',
                'title': title_elem.text,
                'url': link_elem.text,
                'published_date': normalized_date,
                'year': year,
                'category': 'Press Release'
            }
            releases.append(release)
    
    print(f"Found {len(releases)} Johnson & Johnson")
    return releases

#scrape Pfizer
def scrape_pfizer():
    print("Fetching Pfizer ")
    
    url = "https://www.pfizer.com/newsfeed?_format=json"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        root = ET.fromstring(response.content)
        releases = []
        
        for item in root.findall('.//item'):
            try:
                title = item.find('title').text
                link = item.find('link').text
                description = item.find('description').text
                
                # Extract date from description (format: datetime="2026-02-06T11:45:00Z")
                if 'datetime=' in description:
                    date_str = description.split('datetime="')[1].split('"')[0]
                    date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    
                    if date_obj.year >= 2026:
                        normalized_date = date_obj.strftime('%Y-%m-%d')
                        
                        # Extract category
                        category = 'Press Release'
                        if 'Prescription Medicines' in description:
                            category = 'Prescription Medicines'
                        elif 'Medicines' in description:
                            category = 'Medicines'
                        
                        release = {
                            'company': 'Pfizer',
                            'title': title,
                            'url': link,
                            'published_date': normalized_date,
                            'year': date_obj.year,
                            'category': category
                        }
                        releases.append(release)
            except:
                continue
        
        print(f"Found {len(releases)} Pfizer")
        return releases
        
    except Exception as e:
        print(f"Error scraping Pfizer: {e}")
        return []

def main():
    all_releases = []
    
    # Scrape AstraZeneca
    az_releases = scrape_astrazeneca_api()
    all_releases.extend(az_releases)
    
    # Scrape Novo Nordisk
    nn_releases = scrape_novonordisk_api()
    all_releases.extend(nn_releases)
    
    # Scrape Merck
    merck_releases = scrape_merck_api()
    all_releases.extend(merck_releases)
    
    # Scrape Johnson & Johnson
    jnj_releases = scrape_jnj_rss()
    all_releases.extend(jnj_releases)

    # Scrape Johnson & Johnson
    jnj_releases = scrape_jnj_rss()
    all_releases.extend(jnj_releases)

    # Scrape pfizer
    pfizer_releases = scrape_pfizer()
    all_releases.extend(pfizer_releases)
    # Saved to JSON
    output_file = 'pharma_data.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_releases, f, indent=2, ensure_ascii=False)
    
    print(f"\nTotal releases extracted: {len(all_releases)}")
    print(f"Saved to {output_file}")
    
    
    print("\nSummary by company:")
    companies = {}
    for release in all_releases:
        company = release['company']
        companies[company] = companies.get(company, 0) + 1
    
    for company, count in sorted(companies.items()):
        print(f"  {company}: {count}")

if __name__ == '__main__':
    main()
