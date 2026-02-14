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
TEST_PORT = 5555  # Will be updated dynamically if port is in use
BASE_URL = "http://127.0.0.1:5555"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def app(tmp_path_factory):
    """Create and configure a Flask app instance for the test session."""
    # Use a file-based temp DB (in-memory SQLite is thread-local and won't
    # work with the threaded live server)
    db_path = str(tmp_path_factory.mktemp("data") / "test.db")
    test_app = create_app(test_config={
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
        "SECRET_KEY": "test-secret-key",
    })
    with test_app.app_context():
        db.create_all()
    return test_app


@pytest.fixture(scope="module")
def live_server(app):
    """
    Start the Flask app on a background thread so Selenium can connect to it.
    The server is automatically shut down after all tests in this module finish.
    """
    import socket
    global BASE_URL

    # Find a free port dynamically to avoid conflicts
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]

    BASE_URL = f"http://127.0.0.1:{port}"

    server_thread = threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=port, use_reloader=False)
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


class TestRegistrationErrorsGUI:
    """Test 5: Verify registration error handling via RPA."""

    def test_register_empty_fields(self, driver):
        """RPA: Submit registration with empty fields and verify error."""
        driver.get(BASE_URL + "/register")
        time.sleep(1)

        # Submit form with empty fields
        driver.execute_script("""
            const form = document.getElementById('registerForm');
            form.querySelector('[name="username"]').value = '';
            form.querySelector('[name="password"]').value = '';
            form.querySelector('#reg_confirm').value = '';
            form.submit();
        """)

        # Should redirect back to register with error flash
        WebDriverWait(driver, 10).until(EC.url_contains("/register"))
        assert "Please fill out all fields" in driver.page_source, \
            "Should show validation error for empty fields"

    def test_register_duplicate_username(self, driver):
        """RPA: Register with an already-taken username and verify error."""
        driver.get(BASE_URL + "/register")
        time.sleep(1)

        # Try to register with the same username as the earlier test
        driver.execute_script("""
            const form = document.getElementById('registerForm');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = 'AnotherPass123';
            form.querySelector('#reg_confirm').value = 'AnotherPass123';
            form.submit();
        """)

        WebDriverWait(driver, 10).until(EC.url_contains("/register"))
        assert "Username already exists" in driver.page_source, \
            "Should show error for duplicate username"


class TestLoginErrorsGUI:
    """Test 6: Verify login error handling via RPA."""

    def test_login_empty_username(self, driver):
        """RPA: Submit login with empty username."""
        driver.get(BASE_URL + "/login")
        time.sleep(1)

        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = '';
            form.querySelector('[name="password"]').value = 'SomePassword';
            form.submit();
        """)

        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "Please enter your username" in driver.page_source, \
            "Should show error for empty username"

    def test_login_empty_password(self, driver):
        """RPA: Submit login with empty password."""
        driver.get(BASE_URL + "/login")
        time.sleep(1)

        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = '';
            form.submit();
        """)

        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "Please enter your password" in driver.page_source, \
            "Should show error for empty password"

    def test_login_nonexistent_user(self, driver):
        """RPA: Login with a username that doesn't exist."""
        driver.get(BASE_URL + "/login")
        time.sleep(1)

        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = 'nonexistent_user_xyz';
            form.querySelector('[name="password"]').value = 'SomePassword';
            form.submit();
        """)

        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "Username does not exist" in driver.page_source, \
            "Should show error for non-existent username"

    def test_login_wrong_password(self, driver):
        """RPA: Login with correct username but wrong password."""
        driver.get(BASE_URL + "/login")
        time.sleep(1)

        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = 'WrongPassword999';
            form.submit();
        """)

        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "Incorrect password" in driver.page_source, \
            "Should show error for wrong password"


class TestCheckUsernameGUI:
    """Test 7: Verify the username availability API via browser fetch."""

    def test_check_username_empty(self, driver):
        """RPA: Check username API with empty input returns false."""
        driver.get(BASE_URL + "/")
        result = driver.execute_script("""
            const response = await fetch('/api/check_username?username=');
            return await response.json();
        """)
        assert result["exists"] is False, \
            "Empty username check should return exists=false"

    def test_check_username_exists(self, driver):
        """RPA: Check username API with existing user returns true."""
        driver.get(BASE_URL + "/")
        result = driver.execute_script("""
            const response = await fetch('/api/check_username?username=selenium_test_user');
            return await response.json();
        """)
        assert result["exists"] is True, \
            "Existing username should return exists=true"


class TestLogoutFlowGUI:
    """Test 8: Verify the logout flow via RPA."""

    def test_login_then_logout(self, driver):
        """RPA: Login first, then logout and verify redirect to login page."""
        # Login first
        driver.get(BASE_URL + "/login")
        time.sleep(1)
        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = 'TestPassword123';
            form.submit();
        """)
        WebDriverWait(driver, 10).until(
            lambda d: d.current_url == BASE_URL + "/" or "Welcome back" in d.page_source
        )

        # Now logout
        driver.get(BASE_URL + "/logout")
        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "logged out" in driver.page_source.lower(), \
            "Should show logout success message"


class TestPredictPageGUI:
    """Test 9: Verify the predict page renders in different states."""

    def test_predict_page_renders(self, driver):
        """RPA: Navigate to the predict page and verify it loads."""
        driver.get(BASE_URL + "/predict")
        assert driver.title is not None, "Predict page should have a title"
        assert "Internal Server Error" not in driver.page_source, \
            "Predict page should not return a server error"

    def test_predict_page_logged_in(self, driver):
        """RPA: Access predict page while logged in (triggers history query)."""
        # Login first
        driver.get(BASE_URL + "/login")
        time.sleep(1)
        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = 'TestPassword123';
            form.submit();
        """)
        WebDriverWait(driver, 10).until(
            lambda d: d.current_url == BASE_URL + "/" or "Welcome back" in d.page_source
        )

        # Now visit predict page while logged in
        driver.get(BASE_URL + "/predict")
        assert "Internal Server Error" not in driver.page_source, \
            "Predict page should render without errors when logged in"


class TestClearHistoryGUI:
    """Test 10: Verify clear history endpoint via browser fetch."""

    def test_clear_history_unauthorized(self, driver):
        """RPA: Attempt to clear history without being logged in."""
        # Logout first to ensure no session
        driver.get(BASE_URL + "/logout")
        time.sleep(1)

        driver.get(BASE_URL + "/")
        status = driver.execute_script("""
            const response = await fetch('/clear_history', { method: 'POST' });
            return response.status;
        """)
        assert status == 401, \
            "Clear history should return 401 when not logged in"

    def test_clear_history_authorized(self, driver):
        """RPA: Clear history after logging in."""
        # Login first
        driver.get(BASE_URL + "/login")
        time.sleep(1)
        driver.execute_script("""
            const form = document.querySelector('.sign-in-container form');
            form.querySelector('[name="username"]').value = 'selenium_test_user';
            form.querySelector('[name="password"]').value = 'TestPassword123';
            form.submit();
        """)
        WebDriverWait(driver, 10).until(
            lambda d: d.current_url == BASE_URL + "/" or "Welcome back" in d.page_source
        )

        # Now clear history
        status = driver.execute_script("""
            const response = await fetch('/clear_history', { method: 'POST' });
            return response.status;
        """)
        assert status == 204, \
            "Clear history should return 204 when logged in"
