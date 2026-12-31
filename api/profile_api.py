class ProfileAPI:

    def __init__(self, user):
        self.user = user

    def get_profile(self, token):

        headers = {
            "Authorization": f"Bearer {token}"
        }

        response = self.user.client.get(
            "/api/profile",
            headers=headers
        )

        return response.json()