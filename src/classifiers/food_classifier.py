"""Food-related content classifier"""

import re
from typing import Tuple, List
from loguru import logger
from src.classifiers.keywords import FOOD_TAXONOMY, get_all_keywords, get_keyword_weight


class FoodClassifier:
    """Classifier for identifying food-related parliamentary content"""

    def __init__(self, confidence_threshold: float = 0.5):
        self.confidence_threshold = confidence_threshold
        self.keywords = get_all_keywords()
        self.taxonomy = FOOD_TAXONOMY

    def classify(self, text: str, title: str = "") -> Tuple[bool, float, List[str]]:
        """
        Classify text as food-related or not.
        
        Returns:
            Tuple of (is_food_related, confidence_score, matched_keywords)
        """
        if not text:
            return False, 0.0, []

        # Combine title and text, giving more weight to title
        combined_text = f"{title} {title} {text}"
        combined_text_lower = combined_text.lower()

        matched_keywords = []
        total_weight = 0.0
        keyword_count = 0

        # Search for keywords
        for keyword in self.keywords:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, combined_text_lower, re.IGNORECASE))
            
            if matches > 0:
                keyword_weight = get_keyword_weight(keyword)
                # Weight increases with more matches
                weight_contribution = keyword_weight * min(matches, 3)  # Cap at 3 matches
                total_weight += weight_contribution
                keyword_count += 1
                matched_keywords.append(keyword)

        # Calculate confidence score
        if keyword_count == 0:
            confidence_score = 0.0
            is_food_related = False
        else:
            # Normalize by number of unique keywords found
            # More keywords = higher confidence
            confidence_score = min(
                total_weight / (keyword_count * 1.5),  # Normalize
                1.0  # Cap at 1.0
            )
            is_food_related = confidence_score >= self.confidence_threshold

        logger.debug(
            f"Classification: food_related={is_food_related}, "
            f"confidence={confidence_score:.2f}, keywords={len(matched_keywords)}"
        )

        return is_food_related, confidence_score, matched_keywords[:10]  # Top 10 keywords

    def batch_classify(self, texts: List[dict]) -> List[dict]:
        """
        Classify multiple texts in batch.
        
        Args:
            texts: List of dicts with 'text' and optional 'title' keys
            
        Returns:
            List of dicts with classification results
        """
        results = []
        for item in texts:
            text = item.get("text", "")
            title = item.get("title", "")
            is_food, confidence, keywords = self.classify(text, title)
            
            results.append({
                **item,
                "is_food_related": is_food,
                "confidence_score": confidence,
                "matched_keywords": keywords,
            })
        
        return results
