from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from sqlalchemy.orm import Session

from database import SessionLocal
from models import ScheduledPost, User
from twitter_service import TwitterService

_scheduler = None


def _publish_due_posts():
    db: Session = SessionLocal()
    try:
        now = datetime.utcnow()

        due_posts = (
            db.query(ScheduledPost)
            .filter(ScheduledPost.status == "pending")
            .filter(ScheduledPost.scheduled_time <= now)
            .order_by(ScheduledPost.scheduled_time.asc())
            .all()
        )

        if not due_posts:
            return

        twitter_service = TwitterService()

        for post in due_posts:
            user = db.query(User).filter(User.id == post.user_id).first()
            if not user:
                post.status = "failed"
                db.commit()
                continue

            ok = twitter_service.publish_tweet(user, post.content)
            if ok:
                post.status = "published"
                post.published_at = datetime.utcnow()
            else:
                post.status = "failed"

            db.commit()

    except Exception as e:
        # MVP: log simple
        print(f"[scheduler] Error: {e}")
    finally:
        db.close()


def start_scheduler():
    global _scheduler
    if _scheduler is not None:
        return

    _scheduler = BackgroundScheduler(timezone="UTC")
    _scheduler.add_job(_publish_due_posts, "interval", seconds=30, id="publish_due_posts")
    _scheduler.start()

    print("[scheduler] running: checking due posts every 30 seconds")