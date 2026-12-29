
import random
import string
from locustfiles.login_api import LoginAPI

from locust import HttpUser, task, between


class EcommerceUser(HttpUser):

    wait_time = between(1, 3)

    def on_start(self):
        self.login_api = LoginAPI(self)

        self.token = self.login_api.login()

        # Generate random user data
        self.username = (
            "user_" + "".join(
                random.choices(string.ascii_lowercase + string.digits, k=6)
            )
        )

        self.password = "Test@123"

        # Common headers
        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        # Login for each simulated user
        self.login()

    def login(self):

        payload = {
            "username": self.username,
            "password": self.password
        }

        with self.client.post(
            "/api/login",
            json=payload,
            headers=self.headers,
            name="Login",
            catch_response=True
        ) as response:

            if response.status_code == 200:

                response_data = response.json()

                # Extract response values
                self.access_token = response_data["access_token"]
                self.user_id = response_data["user"]["id"]

                response.success()

            else:
                self.access_token = None
                response.failure("Login failed")

    @task
    def get_profile(self):

        if not self.access_token:
            return

        # Use extracted token
        auth_headers = {
            **self.headers,
            "Authorization": f"Bearer {self.access_token}"
        }

        self.client.get(
            "/api/profile",
            headers=auth_headers,
            name="Get Profile"
        )

    @task
    def get_orders(self):

        if not self.access_token:
            return

        auth_headers = {
            **self.headers,
            "Authorization": f"Bearer {self.access_token}"
        }

        self.client.get(
            "/api/orders",
            headers=auth_headers,
            name="Get Orders"
        )
