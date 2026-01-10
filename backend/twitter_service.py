from datetime import datetime


class TwitterService:
    """
    MVP: mock.
    En producción: integrar Twitter/X API.
    """

    def publish_tweet(self, user, content: str) -> bool:
        print("=== [TwitterService MOCK] ===")
        print(f"User: @{user.twitter_username}")
        print(f"Time: {datetime.utcnow().isoformat()}Z")
        print(f"Tweet: {content}")
        print("=============================")
        return True
