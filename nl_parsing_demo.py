#!/usr/bin/env python3
"""
Simple demo of natural language parsing for test scenarios.

This demonstrates the action parsing capabilities without complex imports.
"""

import re
from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class Action:
    """Represents a single test action."""
    action_type: str
    description: str
    parameters: Dict[str, Any]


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
        # Be more specific to avoid matching other actions
        desc_lower = description.lower()
        if any(word in desc_lower for word in ['upload', 'enter', 'type', 'fill', 'click', 'verify', 'wait']):
            return False

        patterns = [
            r'navigate to (.+)',
            r'go to (.+)',
            r'visit (.+)',
            r'open (.+)',
            r'load (.+)'
        ]
        return any(re.search(pattern, desc_lower) for pattern in patterns)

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
            r'input (.+) in (.+)',
            r'enter (.+) into (.+)'  # Added this pattern
        ]
        return any(re.search(pattern, description.lower()) for pattern in patterns)

    def parse(self, description: str) -> Action:
        patterns = [
            r'type (.+) into (.+)',
            r'fill (.+) with (.+)',
            r'enter (.+) in (.+)',
            r'input (.+) in (.+)',
            r'enter (.+) into (.+)'  # Added this pattern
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
            r'wait (\d+) seconds?'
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


class ActionRegistry:
    """Registry of all available action parsers."""

    def __init__(self):
        self.parsers = [
            NavigationParser(),
            ClickParser(),
            TypeParser(),
            UploadParser(),
            AssertionParser(),
            WaitParser()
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


def demo_natural_language_parsing():
    """Demonstrate natural language parsing capabilities."""
    print("🧠 Natural Language Parsing Demo")
    print("=" * 40)

    action_registry = ActionRegistry()

    test_descriptions = [
        "Navigate to the login page",
        "Enter username 'testuser' into the username field",
        "Click the login button",
        "Upload valid image file to the file input",
        "Verify the upload success message appears",
        "Click the submit button",
        "Wait for the confirmation dialog",
        "Verify text 'Success' is visible",
        "Type 'Hello World' into the search box",
        "Wait 2 seconds",
        "Verify search results exist"
    ]

    for i, description in enumerate(test_descriptions, 1):
        print(f"\n📝 Test Action {i}:")
        print(f"   Description: {description}")

        try:
            action = action_registry.parse_description(description)
            print(f"   ✓ Parsed as: {action.action_type}")
            print(f"   Parameters: {action.parameters}")
        except ValueError as e:
            print(f"   ❌ Parsing failed: {e}")

    print("\n✅ Natural language parsing demo completed!")


def demo_scenario_parsing():
    """Demonstrate parsing full scenarios with multiple actions."""
    print("\n📋 Scenario Parsing Demo")
    print("=" * 30)

    action_registry = ActionRegistry()

    scenarios = [
        {
            "name": "User Login",
            "description": "Navigate to the login page. Enter username 'testuser' into the username field. Click the login button."
        },
        {
            "name": "File Upload",
            "description": "Upload valid image file to the file input. Verify the upload success message appears."
        },
        {
            "name": "Search Test",
            "description": "Type 'Hello World' into the search box. Wait 2 seconds. Verify search results exist."
        }
    ]

    for scenario in scenarios:
        print(f"\n🎬 Scenario: {scenario['name']}")
        print(f"   Description: {scenario['description']}")

        # Split into sentences
        sentences = [s.strip() for s in scenario['description'].split('.') if s.strip()]
        print(f"   Sentences: {len(sentences)}")

        actions = []
        for sentence in sentences:
            try:
                action = action_registry.parse_description(sentence)
                actions.append(action)
                print(f"   ✓ {action.action_type}: {sentence}")
            except ValueError as e:
                print(f"   ❌ Failed to parse: {sentence} - {e}")

        print(f"   Total Actions: {len(actions)}")

    print("\n✅ Scenario parsing demo completed!")


def main():
    """Run all demos."""
    print("🚀 Natural Language Test Scenario Parsing Demo")
    print("=" * 55)

    demo_natural_language_parsing()
    demo_scenario_parsing()

    print("\n🎉 All demos completed successfully!")
    print("\n💡 Key Features Demonstrated:")
    print("   • Natural language action parsing")
    print("   • Multiple action types (navigate, click, type, assert, wait)")
    print("   • Parameter extraction from descriptions")
    print("   • Scenario decomposition into individual actions")
    print("   • Error handling for unparseable descriptions")


if __name__ == "__main__":
    main()