# Dynamic Web Content Monitor & Notifier

**Project Status:** Deployed (on home server)

## Project Overview

This project is an automated bot designed to monitor dynamic web pages for new or updated content based on user defined criteria. When a change is detected, the system sends a formatted notification to a designated chat via a messaging API (Telegram). It is engineered for continuous 24/7 operation on my Linux server.

## Technologies Used

-   Python
-   Playwright (for asynchronous browser automation)
-   python-telegram-bot (for API-based notifications)
-   asyncio (for concurrent operations)
-   dotenv (for secure configuration management)
-   Linux (for deployment as a persistent service)

## Key Features

-   **Continuous Monitoring:** Runs autonomously in a timed loop, providing persistent monitoring of a target web page.
-   **Authenticated Session Management:** Manages authenticated sessions using persistent browser state, allowing access to content that requires a user login.
-   **Real-Time Notifications:** Utilizes the Telegram Bot API to send formatted messages for each new data point found.
-   **Persistent State:** Remembers all previously processed data points by saving their state to a JSON file, ensuring notifications are only sent for new content.
-   **Efficient Automation:** Optimised for performance by blocking unnecessary network resources (e.g., images, fonts) and employing a dynamic iteration strategy to handle modern, JavaScript heavy web applications.

## How to Run

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/wsj20/marketplace-notifier.git
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```
3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    playwright install
    ```
4.  **Configure Environment Variables:**
    * Create a `.env` file in the project root to securely store configuration details.
        ```
        # The URL for the initial login page
        LOGIN_URL="https://example.com/login"

        # The specific URL of the web page to monitor
        PAGE_URL="https://example.com/desired_search_page"

        # The base URL for constructing full links
        BASE_URL="https://example.com"

        # The CSS selector that uniquely identifies the repeating items to monitor
        MAIN_LOCATOR="a[data-testid='item-card']"

        # Credentials for the notification API
        TELEGRAM_TOKEN="your_bot_token_here"
        TELEGRAM_CHAT_ID="your_chat_id_here"
        ```
5.  **Save the Authenticated Session State:**
    * This script will open a browser window, allowing you to manually log in to the target website. After logging in, press Enter in the terminal to save the session cookies to a file.
        ```bash
        python save_auth.py
        ```
6.  **Run the Main Application:**
    ```bash
    python scraper.py
    ```

## Conclusion

This project serves as a small framework for automating data monitoring from dynamic web sources. By combining a browser automation engine with a real-time notification system, it provides a practical solution for data acquisition. The final script is optimised for long term autonomous operation on a low power server.

## Contact

Created by Will Clarke
- [LinkedIn](https://www.linkedin.com/in/will-clarke-cs/)
- [GitHub](https://github.com/wsj20)
