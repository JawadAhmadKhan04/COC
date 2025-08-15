import requests
from urllib.parse import urlparse
from sheet_mapper import mapper, SHEET_URL, id_column, link_column
import os
from dotenv import load_dotenv
from collections import defaultdict

# Load environment variables from .env file
load_dotenv()


class GoogleSheets:
    def __init__(self):
        self.data = defaultdict(list)        
        self.API_KEY = os.getenv("SHEETS_API_KEY")
        if not self.API_KEY:
            raise ValueError("SHEETS_API_KEY environment variable is not set. Please set it in your .env file or environment variables.")
        self.spreadsheet_id = self.get_spreadsheet_id(SHEET_URL)
        self.RANGE = ""
        self.id_column = id_column
        self.link_column = link_column


    def get_spreadsheet_id(self, sheet_url):
        path_parts = urlparse(sheet_url).path.split('/')
        try:
            return path_parts[path_parts.index('d') + 1]
        except (ValueError, IndexError):
            raise ValueError("Invalid Google Sheets URL")

    def get_range(self, youtuber_name):
        """
        Returns the sheet name for the given youtuber name
        Example:
            youtuber_name = "C-SILU"
            return "Clash SILU"
        """
        return mapper[youtuber_name]
    
    def process_file_name(self, file_name):
        """
        Youtuber name would be the sheet number
        Base id would be the id of the row
        Example:
            file_name = "C-SILU-12-11_sfsafsadf.png"
            youtuber_name = "C-SILU" which can be later mapped to "Clash SILU"
            base_id = "C-SILU-12-11"
        """
        base_id = file_name.split("_")[0]
        youtuber_name = '-'.join(base_id.split('-')[:-2])
        return youtuber_name, base_id

    def youtuber_helper(self, youtuber_name, base_id):
        """
        Returns the youtube link for the given youtuber name and base id
        Example:
            youtuber_name = "C-SILU"
            base_id = "C-SILU-12-11"
            return "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        """
        for row in self.data[youtuber_name]:
            if row[0] == base_id:   
                return row[-1]
        return None

    def get_youtube_link(self, file_name):
        youtuber_name, base_id = self.process_file_name(file_name)
        if youtuber_name not in self.data:
            self.RANGE = f"{self.get_range(youtuber_name)}!{self.id_column}:{self.link_column}"
            self.url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.spreadsheet_id}/values/{self.RANGE}?key={self.API_KEY}"
            response = requests.get(self.url)
            if response.status_code == 200:
                data = response.json()
                values = data.get("values", [])
                self.data[youtuber_name] = values
                return self.youtuber_helper(youtuber_name, base_id)
            else:
                print(f"Error {response.status_code}: {response.text}")
        else:
            return self.youtuber_helper(youtuber_name, base_id)

# google_sheets = GoogleSheets()
# print(google_sheets.get_youtube_link("C-SILU-12-11_adasdas"))