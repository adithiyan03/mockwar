"""End-to-End tests using Playwright.

Tests the full happy path: signup -> create team -> invite -> post update -> create task
"""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.skip(reason="Requires live Firebase emulator and running server")
class TestHappyPath:
    """E2E tests for the happy path."""

    def test_full_workflow(self, page: Page) -> None:
        """Test the full user workflow.

        This covers:
        1. Landing page
        2. Signup
        3. Dashboard (Create Team)
        4. Team Page (Post Update)
        5. Tasks Page (Create Task)
        """
        # 1. Landing Page
        page.goto("http://localhost:8080")
        expect(page).to_have_title(re.compile("SyncFlow"))
        expect(page.locator("text=Replace Standups")).to_be_visible()

        # 2. Signup
        page.click("text=Get Started")
        expect(page).to_have_url(re.compile(".*signup"))

        page.fill("#name", "Test User")
        page.fill("#email", "test@example.com")
        page.fill("#password", "Password123!")
        page.click("#signup-submit-btn")

        # 3. Dashboard (Create Team)
        expect(page).to_have_url(re.compile(".*dashboard"))
        page.click("#create-team-btn")

        expect(page.locator("#create-team-modal")).to_be_visible()
        page.fill("#team-name", "E2E Test Team")
        page.fill("#team-desc", "Team created by Playwright")
        page.click("button:has-text('Create')")

        # 4. Team Page (Post Update)
        expect(page.locator("text=E2E Test Team")).to_be_visible()
        page.click("text=Post Update")

        expect(page.locator("#post-update-modal")).to_be_visible()
        page.fill("#update-yesterday", "Wrote E2E tests")
        page.fill("#update-today", "Deploying to Cloud Run")
        page.fill("#update-blockers", "None")
        page.click("button:has-text('Post')")

        # 5. Tasks Page (Create Task)
        page.click("text=Tasks")
        expect(page).to_have_url(re.compile(".*tasks"))

        page.click("#create-task-btn")
        expect(page.locator("#create-task-modal")).to_be_visible()
        page.fill("#task-title", "Fix deployment")
        page.fill("#task-desc", "Ensure CI/CD works")
        page.select_option("#task-status", "todo")
        page.click("button:has-text('Create')")

        expect(page.locator("text=Fix deployment")).to_be_visible()

    def test_accessibility(self, page: Page) -> None:
        """Test basic accessibility (axe-core placeholder)."""
        page.goto("http://localhost:8080")
        # In a real environment we would run:
        # from axe_playwright_python.sync_playwright import Axe
        # results = Axe().run(page)
        # assert len(results.violations) == 0
        expect(page.locator("main")).to_be_visible()
