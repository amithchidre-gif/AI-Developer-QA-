"""
Smart selector strategies for Playwright test execution.

This module provides intelligent element selection strategies that try multiple
approaches to locate elements on web pages.
"""

import re
from typing import Optional, List, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.sync_api import Page, Locator


class SelectorStrategy:
    """Base class for selector strategies."""

    def find_element(self, page: "Page", selector: str) -> Optional["Locator"]:
        """Find an element using this strategy. Returns None if not found."""
        raise NotImplementedError


class TextContentStrategy(SelectorStrategy):
    """Find elements by text content."""

    def find_element(self, page: "Page", selector: str) -> Optional["Locator"]:
        """Try to find element by exact text content, then partial text."""
        try:
            # Try exact text match first
            locator = page.locator(f"text={selector}")
            if locator.count() > 0:
                return locator.first

            # Try partial text match
            locator = page.locator(f"text={selector}")
            if locator.count() > 0:
                return locator.first

        except Exception:
            pass
        return None


class AccessibilityStrategy(SelectorStrategy):
    """Find elements by accessibility labels and roles."""

    def find_element(self, page: "Page", selector: str) -> Optional["Locator"]:
        """Try accessibility attributes."""
        try:
            # Try aria-label
            locator = page.locator(f'[aria-label="{selector}"]')
            if locator.count() > 0:
                return locator.first

            # Try aria-labelledby
            locator = page.locator(f'[aria-labelledby="{selector}"]')
            if locator.count() > 0:
                return locator.first

            # Try placeholder text
            locator = page.locator(f'[placeholder="{selector}"]')
            if locator.count() > 0:
                return locator.first

            # Try title attribute
            locator = page.locator(f'[title="{selector}"]')
            if locator.count() > 0:
                return locator.first

        except Exception:
            pass
        return None


class TestIdStrategy(SelectorStrategy):
    """Find elements by data-testid attributes."""

    def find_element(self, page: "Page", selector: str) -> Optional["Locator"]:
        """Try data-testid attributes."""
        try:
            # Try data-testid
            locator = page.locator(f'[data-testid="{selector}"]')
            if locator.count() > 0:
                return locator.first

            # Try data-test-id
            locator = page.locator(f'[data-test-id="{selector}"]')
            if locator.count() > 0:
                return locator.first

            # Try data-cy (Cypress convention)
            locator = page.locator(f'[data-cy="{selector}"]')
            if locator.count() > 0:
                return locator.first

        except Exception:
            pass
        return None


class CssSelectorStrategy(SelectorStrategy):
    """Find elements using CSS selectors."""

    def find_element(self, page: "Page", selector: str) -> Optional["Locator"]:
        """Try CSS selector directly."""
        try:
            locator = page.locator(selector)
            if locator.count() > 0:
                return locator.first
        except Exception:
            pass
        return None


class XPathStrategy(SelectorStrategy):
    """Find elements using XPath expressions."""

    def find_element(self, page: "Page", selector: str) -> Optional["Locator"]:
        """Try XPath selector."""
        try:
            # If it looks like XPath, use it directly
            if selector.startswith('//') or selector.startswith('.//'):
                locator = page.locator(f'xpath={selector}')
                if locator.count() > 0:
                    return locator.first

            # Try to convert simple selectors to XPath
            if '.' in selector or '#' in selector:
                xpath = f"//*[@class='{selector}'] | //*[@id='{selector}']"
                locator = page.locator(f'xpath={xpath}')
                if locator.count() > 0:
                    return locator.first

        except Exception:
            pass
        return None


class SmartSelector:
    """Intelligent element selector that tries multiple strategies."""

    def __init__(self):
        self.strategies = [
            TextContentStrategy(),
            AccessibilityStrategy(),
            TestIdStrategy(),
            CssSelectorStrategy(),
            XPathStrategy()
        ]

    def find_element(self, page: "Page", selector: str, timeout: int = 5000) -> Optional["Locator"]:
        """
        Find an element using multiple strategies in order.

        Args:
            page: Playwright page object
            selector: Element selector/description
            timeout: Timeout in milliseconds

        Returns:
            Locator if found, None otherwise
        """
        # Clean up the selector
        selector = selector.strip()

        # Try each strategy
        for strategy in self.strategies:
            try:
                locator = strategy.find_element(page, selector)
                if locator and locator.is_visible(timeout=timeout):
                    return locator
            except Exception:
                continue

        return None

    def find_elements(self, page: "Page", selector: str, timeout: int = 5000) -> List["Locator"]:
        """
        Find all matching elements using multiple strategies.

        Args:
            page: Playwright page object
            selector: Element selector/description
            timeout: Timeout in milliseconds

        Returns:
            List of matching locators
        """
        selector = selector.strip()
        elements = []

        # Try each strategy and collect all matches
        for strategy in self.strategies:
            try:
                locator = strategy.find_element(page, selector)
                if locator:
                    # Get all matching elements
                    count = locator.count()
                    for i in range(count):
                        elem = locator.nth(i)
                        if elem.is_visible(timeout=timeout) and elem not in elements:
                            elements.append(elem)
            except Exception:
                continue

        return elements

    def wait_for_element(self, page: "Page", selector: str, timeout: int = 10000) -> Optional["Locator"]:
        """
        Wait for an element to appear using smart selection.

        Args:
            page: Playwright page object
            selector: Element selector/description
            timeout: Timeout in milliseconds

        Returns:
            Locator if found within timeout, None otherwise
        """
        import time
        start_time = time.time()

        while (time.time() - start_time) * 1000 < timeout:
            locator = self.find_element(page, selector, timeout=1000)
            if locator:
                return locator
            time.sleep(0.1)

        return None


# Global instance for easy access
smart_selector = SmartSelector()