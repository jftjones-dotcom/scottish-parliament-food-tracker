"""UK Parliament Hansard API client"""

import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger
from urllib.parse import urljoin


class HansardScraper:
    """Fetch data from UK Parliament Hansard API"""

    BASE_URL = "https://members.parliament.uk/api/"
    
    ENDPOINTS = {
        "debates": "activities/debates/search",
        "written_questions": "activities/writtenquestions/search",
        "oral_questions": "activities/oralquestions/search",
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

    def search_debates(self, search_term: str) -> List[Dict]:
        """
        Search for debates containing search term.
        
        Args:
            search_term: Term to search for
            
        Returns:
            List of debate records
        """
        logger.info(f"Searching debates for: {search_term}")
        
        params = {
            "searchTerm": search_term,
            "skip": 0,
            "take": 100,
        }
        
        data = self._make_request(self.ENDPOINTS["debates"], params)
        
        if data:
            debates = data.get("value", [])
            logger.info(f"Found {len(debates)} debates")
            return debates
        
        return []

    def search_written_questions(self, search_term: str) -> List[Dict]:
        """
        Search for written questions containing search term.
        
        Args:
            search_term: Term to search for
            
        Returns:
            List of written question records
        """
        logger.info(f"Searching written questions for: {search_term}")
        
        params = {
            "searchTerm": search_term,
            "skip": 0,
            "take": 100,
        }
        
        data = self._make_request(self.ENDPOINTS["written_questions"], params)
        
        if data:
            questions = data.get("value", [])
            logger.info(f"Found {len(questions)} written questions")
            return questions
        
        return []

    def search_oral_questions(self, search_term: str) -> List[Dict]:
        """
        Search for oral questions containing search term.
        
        Args:
            search_term: Term to search for
            
        Returns:
            List of oral question records
        """
        logger.info(f"Searching oral questions for: {search_term}")
        
        params = {
            "searchTerm": search_term,
            "skip": 0,
            "take": 100,
        }
        
        data = self._make_request(self.ENDPOINTS["oral_questions"], params)
        
        if data:
            questions = data.get("value", [])
            logger.info(f"Found {len(questions)} oral questions")
            return questions
        
        return []

    def search_all(self, search_term: str) -> List[Dict]:
        """
        Search all activity types for a search term.
        
        Args:
            search_term: Term to search for
            
        Returns:
            Combined list of all matching activities
        """
        logger.info(f"Searching all Hansard records for: {search_term}")
        
        activities = []
        
        debates = self.search_debates(search_term)
        written_qs = self.search_written_questions(search_term)
        oral_qs = self.search_oral_questions(search_term)
        
        activities.extend([(d, "debate") for d in debates])
        activities.extend([(wq, "written_question") for wq in written_qs])
        activities.extend([(oq, "oral_question") for oq in oral_qs])
        
        logger.info(f"Total activities found: {len(activities)}")
        
        return activities
