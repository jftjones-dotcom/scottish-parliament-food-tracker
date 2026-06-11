"""Tests for classification module"""

import pytest
from src.classifiers.food_classifier import FoodClassifier


class TestFoodClassifier:
    """Test food classifier"""

    def setup_method(self):
        """Setup test fixtures"""
        self.classifier = FoodClassifier(confidence_threshold=0.5)

    def test_classify_food_related_content(self):
        """Test classification of food-related content"""
        text = "Discussion on Scottish food security and agricultural policy"
        is_food, confidence, keywords = self.classifier.classify(text)
        
        assert is_food is True
        assert confidence > 0.5
        assert len(keywords) > 0
        assert any(kw in keywords for kw in ["food security", "agriculture", "agricultural"])

    def test_classify_non_food_content(self):
        """Test classification of non-food content"""
        text = "Discussion on transport infrastructure and road safety"
        is_food, confidence, keywords = self.classifier.classify(text)
        
        assert is_food is False
        assert confidence < 0.5

    def test_classify_empty_text(self):
        """Test classification of empty text"""
        is_food, confidence, keywords = self.classifier.classify("")
        
        assert is_food is False
        assert confidence == 0.0
        assert len(keywords) == 0

    def test_batch_classify(self):
        """Test batch classification"""
        texts = [
            {"text": "Food security in Scotland", "title": "Policy"},
            {"text": "Transport and infrastructure", "title": "Roads"},
        ]
        
        results = self.classifier.batch_classify(texts)
        
        assert len(results) == 2
        assert results[0]["is_food_related"] is True
        assert results[1]["is_food_related"] is False
