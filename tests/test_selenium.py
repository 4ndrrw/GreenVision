"""
Part 5: Robotic Process Automation (RPA) – Selenium GUI Testing
================================================================
This module demonstrates the use of Selenium WebDriver as an RPA tool
to perform automated GUI testing on the GreenVision AI Flask application.

Selenium automates a real browser (Chrome in headless mode) to simulate
user interactions such as clicking buttons, filling forms, and navigating
between pages — validating that the UI behaves correctly end-to-end.

Reference: https://www.uipath.com/blog/rpa/gui-automation-key-to-automating-interfaces
"""

import pytest
import threading
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from app.app import create_app
from app.utils.database import db

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_URL = "http://127.0.0.1:5555"  # Non-standard port to avoid conflicts


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def app():
    """Create and configure a Flask app instance for the test session."""
    app = create_app()
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        SECRET_KEY="test-secret-key",
    )
    with app.app_context():
        db.create_all()
    return app


@pytest.fixture(scope="module")
def live_server(app):
    """
    Start the Flask app on a background thread so Selenium can connect to it.
    The server is automatically shut down after all tests in this module finish.
    """
    server_thread = threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=5555, use_reloader=False)
    )
    server_thread.daemon = True
    server_thread.start()
    time.sleep(1)  # Give the server a moment to boot
    yield
    # Daemon thread will be killed when the test process ends


@pytest.fixture(scope="module")
def driver(live_server):
    """
    Create a headless Chrome WebDriver instance.
    Headless mode means no visible browser window is opened, which is
    ideal for CI/CD pipelines and automated testing environments.
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    browser = webdriver.Chrome(options=chrome_options)
    browser.implicitly_wait(5)  # Wait up to 5s for elements to appear
    yield browser
    browser.quit()


# ---------------------------------------------------------------------------
# RPA GUI Test Cases
# ---------------------------------------------------------------------------

class TestHomePageGUI:
    """Test 1: Verify the home page loads and displays key UI elements."""

    def test_home_page_title(self, driver):
        """RPA: Navigate to home page and verify the page title."""
        driver.get(BASE_URL + "/")
        assert "GreenVision" in driver.title, \
            f"Expected 'GreenVision' in title, got '{driver.title}'"

    def test_home_page_content(self, driver):
        """RPA: Verify the home page renders key branding content."""
        driver.get(BASE_URL + "/")
        page_source = driver.page_source
        assert "GreenVision" in page_source, \
            "Home page should contain 'GreenVision' branding text"


class TestLoginPageGUI:
    """Test 2: Verify the login page is accessible and renders correctly."""

    def test_login_page_loads(self, driver):
        """RPA: Navigate to the login page and verify it renders."""
        driver.get(BASE_URL + "/login")
        assert "Welcome Back" in driver.page_source, \
            "Login page should display 'Welcome Back' heading"

    def test_login_form_elements_exist(self, driver):
        """RPA: Verify the login form contains username and password fields."""
        driver.get(BASE_URL + "/login")
        username_field = driver.find_element(By.NAME, "username")
        password_field = driver.find_element(By.NAME, "password")
        assert username_field is not None, "Username field should exist"
        assert password_field is not None, "Password field should exist"


class TestRegistrationFlowGUI:
    """Test 3: Full end-to-end registration and login flow using RPA."""

    def test_register_new_user(self, driver):
        """RPA: Automate the user registration form submission."""
        driver.get(BASE_URL + "/register")
        # Wait for the animation to complete (the sign-up form animates in)
        time.sleep(1)

        # Use JavaScript to fill the form fields directly (bypasses CSS animation issues)
        driver.execute_script("""
            const form = document.getElementById('registerForm');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = 'TestPassword123';
            form.querySelector('#reg_confirm').value = 'TestPassword123';
            form.submit();
        """)

        # After successful registration, user should be redirected to login
        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "/login" in driver.current_url, \
            "After registration, user should be redirected to login page"

    def test_login_with_registered_user(self, driver):
        """RPA: Automate login with the previously registered user."""
        driver.get(BASE_URL + "/login")
        time.sleep(1)

        # Use JavaScript to fill and submit the login form
        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = 'TestPassword123';
            form.submit();
        """)

        # After successful login, user should be redirected to home page
        WebDriverWait(driver, 10).until(
            lambda d: d.current_url == BASE_URL + "/" or "Welcome back" in d.page_source
        )
        assert "/" in driver.current_url, \
            "User should be logged in and redirected"


class TestPredictPageGUI:
    """Test 4: Verify the predict page is navigable."""

    def test_predict_page_renders(self, driver):
        """RPA: Navigate to the predict page and verify it loads."""
        driver.get(BASE_URL + "/predict")
        assert driver.title is not None, "Predict page should have a title"
        # Verify we got a valid page (not a 500 error)
        assert "Internal Server Error" not in driver.page_source, \
            "Predict page should not return a server error"
