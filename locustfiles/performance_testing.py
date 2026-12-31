import random
from locust import HttpUser, task, between
from helper import helper


class RestfulBookerUser(HttpUser):
    """
    Simulates a user interacting with the restful-booker API for load testing.
    """
    # Wait between 1 and 3 seconds between tasks to simulate user think time
    wait_time = between(1, 3)
    host = 'https://restful-booker.herokuapp.com'

    def on_start(self):
        """
        Executed when a virtual user starts. We use this to authenticate
        and set up the session headers for subsequent tasks.
        """
        self.booking_ids = []  # Keep track of bookings created by this user

        api_url = "/auth"
        payload = {
            "username": "admin",
            "password": "password123"
        }
        headers = {'Content-Type': 'application/json', 'Accept': '*/*'}

        # We use catch_response to handle authentication failures gracefully in the Locust UI
        with self.client.post(api_url, json=payload, headers=headers, name="Login", catch_response=True) as response:
            if response.status_code == 200:
                token = response.json().get('token')
                self.auth_headers = {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    'Cookie': f'token={token}'
                }
                response.success()
            else:
                response.failure(f"Login failed with status {response.status_code}")
                self.auth_headers = None

    @task  # Higher weight means this task runs more often
    def create_booking(self):
        """
        Simulates creating a new booking.
        """
        api_url = '/booking'
        payload = {
            "firstname": "Tanzim",
            "lastname": "Emon",
            "totalprice": 1020,
            "depositpaid": True,
            "bookingdates": {
                "checkin": "2018-01-01",
                "checkout": "2019-01-01"
            },
            "additionalneeds": "Breakfast"
        }

        headers = {'Content-Type': 'application/json', 'Accept': 'application/json'}

        with self.client.post(api_url, json=payload, headers=headers, name='Create Booking',
                              catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                if 'bookingid' in data:
                    self.booking_ids.append(data['bookingid'])
                response.success()
            else:
                response.failure(f"Create failed: {response.status_code}")

    @task
    def get_booking(self):
        """
        Simulates retrieving an existing booking.
        """
        if not self.booking_ids:
            return  # Skip if this user hasn't created any bookings yet

        booking_id = random.choice(self.booking_ids)
        api_url = f'/booking/{booking_id}'
        headers = {'Accept': 'application/json'}

        # The 'name' parameter groups all requests under a single label in Locust reports
        # instead of creating a unique row for every single booking ID
        self.client.get(api_url, headers=headers, name='Get Booking')

    @task
    def update_booking_put(self):
        """
        Simulates fully updating a booking.
        """
        if not self.booking_ids or not self.auth_headers:
            return

        booking_id = random.choice(self.booking_ids)
        api_url = f'/booking/{booking_id}'
        payload = {
            "firstname": "Tanzim",
            "lastname": "Emon",
            "totalprice": 1020,
            "depositpaid": True,
            "bookingdates": {
                "checkin": "2018-01-01",
                "checkout": "2019-01-01"
            },
            "additionalneeds": "Breakfast"
        }

        self.client.put(api_url, json=payload, headers=self.auth_headers, name='Update Booking')

    @task
    def update_booking_patch(self):
        """
        Simulates partially updating a booking.
        """
        if not self.booking_ids or not self.auth_headers:
            return

        booking_id = random.choice(self.booking_ids)
        api_url = f'/booking/{booking_id}'
        payload = {
            "firstname": helper.generate_random_first_name(),
            "lastname": helper.generate_random_last_name()
        }

        self.client.patch(api_url, json=payload, headers=self.auth_headers, name='Update Booking By PATCH')