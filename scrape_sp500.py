import requests
import csv
from bs4 import BeautifulSoup
import os

def scrape_sp500_to_csv(filename="sp500_companies.csv"):
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    
    # Wikipedia requires a user-agent to prevent 403 Forbidden errors
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        print(f"Fetching data from {url}...")
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise an error for bad status codes

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # The main table has the specific ID 'constituents'
        table = soup.find('table', {'id': 'constituents'})
        
        if not table:
            print("Error: Could not find the 'constituents' table on the page.")
            return

        # Extract headers to verify column positions
        # We expect: Symbol, Security, GICS Sector, GICS Sub-Industry, Headquarters Location
        # But we only want specific ones.
        rows = table.find_all('tr')
        
        # Prepare data list
        company_data = []
        
        # Skip the header row [0] and iterate through data rows
        for row in rows[1:]:
            cols = row.find_all('td')
            if not cols:
                continue
            
            # Extract text and strip whitespace/newlines
            # Column indices based on current Wikipedia structure:
            # 0: Symbol
            # 1: Security
            # 2: GICS Sector
            # 3: GICS Sub-Industry (Skipping)
            # 4: Headquarters Location
            
            symbol = cols[0].text.strip()
            security = cols[1].text.strip()
            sector = cols[2].text.strip()
            location = cols[4].text.strip()
            
            company_data.append([symbol, security, sector, location])

        # Write to CSV
        with open(filename, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            # Write the custom header you requested
            writer.writerow(["Symbol (Ticker)", "Security (Company Name)", "GICS Sector (Industry)", "Headquarters Location"])
            writer.writerows(company_data)

        print(f"Success! Scraped {len(company_data)} companies.")
        print(f"Data saved to: {os.path.abspath(filename)}")

    except requests.exceptions.RequestException as e:
        print(f"Network error: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    scrape_sp500_to_csv()