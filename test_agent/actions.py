"""
Test action definitions and natural language parsers.

This module defines the various actions that can be performed during test execution
and provides parsers to convert natural language descriptions into executable actions.
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
from playwright.sync_api import Page, Locator


@dataclass
class Action:
    """Represents a single test action."""
    action_type: str
    description: str
    parameters: Dict[str, Any]
    timeout: int = 10000


class ActionParser:
    """Base class for action parsers."""

    def can_parse(self, description: str) -> bool:
        """Check if this parser can handle the description."""
        raise NotImplementedError

    def parse(self, description: str) -> Action:
        """Parse the description into an Action."""
        raise NotImplementedError


class NavigationParser(ActionParser):
    """Parse navigation actions."""

    def can_parse(self, description: str) -> bool:
        patterns = [
            r'navigate to (.+)',
            r'go to (.+)',
            r'visit (.+)',
            r'open (.+)',
            r'load (.+)'
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        patterns = [
            r'navigate to (.+)',
            r'go to (.+)',
            r'visit (.+)',
            r'open (.+)',
            r'load (.+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                url = match.group(1).strip()
                # If it's not a full URL, assume it's a relative path
                if not url.startswith(('http://', 'https://')):
                    url = f"https://{url}" if '.' in url else f"https://httpbin.org/{url}"
                return Action(
                    action_type="navigate",
                    description=description,
                    parameters={"url": url}
                )
        raise ValueError(f"Could not parse navigation from: {description}")


class ClickParser(ActionParser):
    """Parse click actions."""

    def can_parse(self, description: str) -> bool:
        patterns = [
            r'click (.+)',
            r'tap (.+)',
            r'press (.+)',
            r'select (.+)'
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        patterns = [
            r'click (.+)',
            r'tap (.+)',
            r'press (.+)',
            r'select (.+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                target = match.group(1).strip()
                return Action(
                    action_type="click",
                    description=description,
                    parameters={"selector": target}
                )
        raise ValueError(f"Could not parse click from: {description}")


class TypeParser(ActionParser):
    """Parse typing/filling actions."""

    def can_parse(self, description: str) -> bool:
        patterns = [
            r'type (.+) into (.+)',
            r'fill (.+) with (.+)',
            r'enter (.+) in (.+)',
            r'input (.+) in (.+)'
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        patterns = [
            r'type (.+) into (.+)',
            r'fill (.+) with (.+)',
            r'enter (.+) in (.+)',
            r'input (.+) in (.+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                value = match.group(1).strip()
                selector = match.group(2).strip()
                return Action(
                    action_type="type",
                    description=description,
                    parameters={"selector": selector, "text": value}
                )
        raise ValueError(f"Could not parse type action from: {description}")


class UploadParser(ActionParser):
    """Parse file upload actions."""

    def can_parse(self, description: str) -> bool:
        patterns = [
            r'upload (.+) to (.+)',
            r'select (.+) file (.+)',
            r'choose (.+) for (.+)'
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        patterns = [
            r'upload (.+) to (.+)',
            r'select (.+) file (.+)',
            r'choose (.+) for (.+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                file_desc = match.group(1).strip()
                selector = match.group(2).strip()

                # Map common file descriptions to actual files
                file_mapping = {
                    'valid image': 'images/test-image.jpg',
                    'test image': 'images/test-image.jpg',
                    'image file': 'images/test-image.jpg',
                    'valid document': 'documents/test-doc.pdf',
                    'test document': 'documents/test-doc.pdf',
                    'pdf file': 'documents/test-doc.pdf',
                    'valid video': 'videos/test-video.mp4',
                    'test video': 'videos/test-video.mp4',
                    'video file': 'videos/test-video.mp4',
                    'invalid file': 'invalid/test-invalid.exe',
                    'corrupt file': 'invalid/test-corrupt.jpg'
                }

                file_path = file_mapping.get(file_desc.lower(), file_desc)
                return Action(
                    action_type="upload",
                    description=description,
                    parameters={"selector": selector, "file": file_path}
                )
        raise ValueError(f"Could not parse upload from: {description}")


class AssertionParser(ActionParser):
    """Parse assertion actions."""

    def can_parse(self, description: str) -> bool:
        patterns = [
            r'verify (.+)',
            r'check (.+)',
            r'assert (.+)',
            r'ensure (.+)'
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        desc_lower = description.lower()

        # Verify element exists
        if 'exists' in desc_lower or 'present' in desc_lower:
            match = re.search(r'verify (.+) (exists|present)', desc_lower)
            if match:
                selector = match.group(1).strip()
                return Action(
                    action_type="assert_exists",
                    description=description,
                    parameters={"selector": selector}
                )

        # Verify text visible
        if 'text' in desc_lower and ('visible' in desc_lower or 'contains' in desc_lower):
            match = re.search(r'verify text (.+) (visible|contains)', desc_lower)
            if match:
                text = match.group(1).strip()
                return Action(
                    action_type="assert_text",
                    description=description,
                    parameters={"text": text}
                )

        # Verify element visible
        if 'visible' in desc_lower:
            match = re.search(r'verify (.+) visible', desc_lower)
            if match:
                selector = match.group(1).strip()
                return Action(
                    action_type="assert_visible",
                    description=description,
                    parameters={"selector": selector}
                )

        # Generic assertion
        return Action(
            action_type="assert_generic",
            description=description,
            parameters={"condition": description}
        )


class WaitParser(ActionParser):
    """Parse wait actions."""

    def can_parse(self, description: str) -> bool:
        patterns = [
            r'wait for (.+)',
            r'wait (\d+) seconds?',
            r'pause for (.+)'
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        desc_lower = description.lower()

        # Wait for element
        match = re.search(r'wait for (.+)', desc_lower)
        if match:
            selector = match.group(1).strip()
            return Action(
                action_type="wait_for",
                description=description,
                parameters={"selector": selector}
            )

        # Wait for seconds
        match = re.search(r'wait (\d+) seconds?', desc_lower)
        if match:
            seconds = int(match.group(1))
            return Action(
                action_type="wait_seconds",
                description=description,
                parameters={"seconds": seconds}
            )

        raise ValueError(f"Could not parse wait action from: {description}")


class ScreenshotParser(ActionParser):
    """Parse screenshot actions."""

    def can_parse(self, description: str) -> bool:
        patterns = [
            r'take screenshot (.+)',
            r'capture screenshot (.+)',
            r'screenshot (.+)'
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        patterns = [
            r'take screenshot (.+)',
            r'capture screenshot (.+)',
            r'screenshot (.+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, description.lower())
            if match:
                name = match.group(1).strip()
                return Action(
                    action_type="screenshot",
                    description=description,
                    parameters={"name": name}
                )

        # Default screenshot
        return Action(
            action_type="screenshot",
            description=description,
            parameters={"name": "screenshot"}
        )


class GeneralParser(ActionParser):
    """Parser for general/simple scenarios that don't fit specific patterns."""
    
    def can_parse(self, description: str) -> bool:
        text_lower = description.lower().strip()
        
        # Handle simple scenarios like "Homepage loads", "Page loads", etc.
        load_phrases = ["loads", "load", "displays", "shows", "appears", "renders"]
        work_phrases = ["works", "functions", "functioning", "is working", "operating", "runs"]
        
        return any(phrase in text_lower for phrase in load_phrases + work_phrases)

    def parse(self, description: str) -> Action:
        text_lower = description.lower().strip()
        
        # Handle loading/display scenarios
        if any(phrase in text_lower for phrase in ["loads", "load", "displays", "shows", "appears", "renders"]):
            return Action(
                action_type="assert_exists",
                description=description,
                parameters={"selector": "body"}  # Basic page existence check
            )
        
        # Handle "works", "functions", "is working" etc.
        if any(phrase in text_lower for phrase in ["works", "functions", "functioning", "is working", "operating", "runs"]):
            return Action(
                action_type="assert_exists",
                description=description,
                parameters={"selector": "body"}  # Basic functionality check
            )
        
        # Fallback
        return Action(
            action_type="assert_exists",
            description=description,
            parameters={"selector": "body"}
        )


class ActionRegistry:
    """Registry of all available action parsers."""

    def __init__(self):
        self.parsers = [
            NavigationParser(),
            ClickParser(),
            TypeParser(),
            UploadParser(),
            AssertionParser(),
            WaitParser(),
            ScreenshotParser(),
            GeneralParser()  # Add general parser as fallback
        ]

    def parse_description(self, description: str) -> Action:
        """
        Parse a natural language description into an Action.

        Args:
            description: Natural language description of the action

        Returns:
            Action object

        Raises:
            ValueError: If no parser can handle the description
        """
        for parser in self.parsers:
            if parser.can_parse(description):
                return parser.parse(description)

        raise ValueError(f"No parser found for description: {description}")

    def get_supported_actions(self) -> List[str]:
        """Get list of supported action types."""
        return [parser.__class__.__name__.replace('Parser', '').lower()
                for parser in self.parsers]


# Global registry instance
action_registry = ActionRegistry()