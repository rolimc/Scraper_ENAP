import json
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager
from fake_useragent import UserAgent


def scrape_gov_services():
    """
    Scrapes the first page of services from gov.br.

    Returns:
        list: A list of dictionaries, where each dictionary contains the 'title' and 'url' of a service.
    """
    # Set up Firefox options with a fake user-agent
    ua = UserAgent()
    user_agent = ua.random
    options = webdriver.FirefoxOptions()
    options.set_preference("general.useragent.override", user_agent)
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    # Set up WebDriver for Firefox
    service = Service(GeckoDriverManager().install())
    driver = webdriver.Firefox(service=service, options=options)

    try:
        # Open the URL
        url = "https://www.gov.br/pt-br"
        driver.get(url)

        # Handle cookie consent banner
        try:
            cookie_button_xpath = "//button[text()='Aceitar cookies']"
            cookie_wait = WebDriverWait(driver, 5)
            cookie_button = cookie_wait.until(EC.element_to_be_clickable((By.XPATH, cookie_button_xpath)))
            cookie_button.click()
        except Exception as e:
            print("Could not find or click cookie consent button. Continuing...")

        # Wait for the main content area to be visible
        try:
            wait = WebDriverWait(driver, 20)
            container_xpath = "//*[@id='content']"
            wait.until(EC.visibility_of_element_located((By.XPATH, container_xpath)))
        except Exception as e:
            print(f"An error occurred while waiting for the page to load: {e}")
            # Optionally, save a screenshot for debugging even in the final version
            # driver.save_screenshot('error_screenshot.png')
            raise e

        # Find all the links within the main content area
        results_xpath = "//*[@id='content']//a"
        results = driver.find_elements(By.XPATH, results_xpath)

        # Extract title and URL
        collected_data = []
        for result in results:
            try:
                title = result.text
                service_url = result.get_attribute('href')
                if title and service_url:
                    collected_data.append({"titulo": title.strip(), "url": service_url})
            except Exception:
                # If title is not found, skip this item
                continue

        return collected_data

    finally:
        # Close the browser
        driver.quit()

if __name__ == "__main__":
    data = scrape_gov_services()
    # Print the result as a JSON formatted string for clear output
    print(json.dumps(data, indent=2, ensure_ascii=False))
