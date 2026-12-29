class LoginAPI:

    def __init__(self, user):
        self.user = user

    def login(self):

        response = self.user.client.post(
            "/api/login",
            json={
                "username": "testuser",
                "password": "Test@123"
            }
        )

        if response.status_code == 200:
            return response.json()["access_token"]

        return None