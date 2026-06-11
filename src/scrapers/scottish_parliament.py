"""Scottish Parliament API client"""

import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger
from urllib.parse import urljoin


class ScottishParliamentScraper:
    """Fetch data from Scottish Parliament Open Data API"""

    BASE_URL = "https://data.parliament.scot/"
    
    ENDPOINTS = {
        "questions": "api/questions",
        "debates": "api/debates",
        "official_reports": "api/official-reports",
        "committees": "api/committees",
    }

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Scottish-Parliament-Food-Tracker/1.0"
        })

    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """Make HTTP request to API"""
        url = urljoin(self.BASE_URL, endpoint)
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            return None

    def get_recent_questions(self, days: int = 7) -> List[Dict]:
        """
        Get recent parliamentary questions.
        
        Args:
            days: Number of days to look back
            
        Returns:
            List of question records
        """
        logger.info(f"Fetching questions from last {days} days")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        params = {
            "format": "json",
            "from_date": start_date.isoformat(),
            "to_date": end_date.isoformat(),
        }
        
        data = self._make_request(self.ENDPOINTS["questions"], params)
        
        if data:
            questions = data.get("items", [])
            logger.info(f"Retrieved {len(questions)} questions")
            return questions
        
        return []

    def get_recent_debates(self, days: int = 7) -> List[Dict]:
        """
        Get recent parliamentary debates.
        
        Args:
            days: Number of days to look back
            
        Returns:
            List of debate records
        """
        logger.info(f"Fetching debates from last {days} days")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        params = {
            "format": "json",
            "from_date": start_date.isoformat(),
            "to_date": end_date.isoformat(),
        }
        
        data = self._make_request(self.ENDPOINTS["debates"], params)
        
        if data:
            debates = data.get("items", [])
            logger.info(f"Retrieved {len(debates)} debates")
            return debates
        
        return []

    def get_official_reports(self, days: int = 7) -> List[Dict]:
        """
        Get recent official reports and proceedings.
        
        Args:
            days: Number of days to look back
            
        Returns:
            List of official report records
        """
        logger.info(f"Fetching official reports from last {days} days")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        params = {
            "format": "json",
            "from_date": start_date.isoformat(),
            "to_date": end_date.isoformat(),
        }
        
        data = self._make_request(self.ENDPOINTS["official_reports"], params)
        
        if data:
            reports = data.get("items", [])
            logger.info(f"Retrieved {len(reports)} official reports")
            return reports
        
        return []

    def get_committee_reports(self, days: int = 7) -> List[Dict]:
        """
        Get recent committee reports.
        
        Args:
            days: Number of days to look back
            
        Returns:
            List of committee records
        """
        logger.info(f"Fetching committee reports from last {days} days")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        params = {
            "format": "json",
            "from_date": start_date.isoformat(),
            "to_date": end_date.isoformat(),
        }
        
        data = self._make_request(self.ENDPOINTS["committees"], params)
        
        if data:
            reports = data.get("items", [])
            logger.info(f"Retrieved {len(reports)} committee records")
            return reports
        
        return []

    def fetch_all_publications(self, days: int = 7) -> List[Dict]:
        """
        Fetch all types of publications from the last N days.
        
        Args:
            days: Number of days to look back
            
        Returns:
            Combined list of all publications
        """
        logger.info(f"Fetching all publications from last {days} days")
        
        publications = []
        
        # Fetch each type
        questions = self.get_recent_questions(days)
        debates = self.get_recent_debates(days)
        reports = self.get_official_reports(days)
        committees = self.get_committee_reports(days)
        
        # Add type labels
        publications.extend([(q, "question") for q in questions])
        publications.extend([(d, "debate") for d in debates])
        publications.extend([(r, "report") for r in reports])
        publications.extend([(c, "committee") for c in committees])
        
        logger.info(f"Total publications fetched: {len(publications)}")
        
        return publications
