"""Database seeding utility to create default users and projects."""

import os
import sys
import uuid

# Add backend root to python path for standalone execution
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)

from app.database import SyncSessionLocal
from app.models.project import Project
from app.models.user import User
from app.utils.security import hash_password


def seed_db():
    """Seed the database with initial admin, user, and project records."""
    print("Initializing database seeding...")
    db = SyncSessionLocal()
    try:
        # 1. Seed Admin user
        admin = db.query(User).filter(User.email == "admin@webvault.io").first()
        if not admin:
            admin = User(
                id=uuid.uuid4(),
                email="admin@webvault.io",
                username="admin",
                full_name="Super Admin",
                hashed_password=hash_password("AdminSecret123!"),
                role="admin",
                is_active=True,
                is_verified=True,
                plan="enterprise",
                crawl_quota=1000,
            )
            db.add(admin)
            print("Created admin user: admin@webvault.io")
        else:
            print("Admin user already exists")

        # 2. Seed Default user
        user = db.query(User).filter(User.email == "user@webvault.io").first()
        if not user:
            user = User(
                id=uuid.uuid4(),
                email="user@webvault.io",
                username="user",
                full_name="WebVault User",
                hashed_password=hash_password("UserSecret123!"),
                role="user",
                is_active=True,
                is_verified=True,
                plan="free",
                crawl_quota=10,
            )
            db.add(user)
            print("Created default user: user@webvault.io")
        else:
            print("Default user already exists")

        db.commit()

        # Refresh users to read IDs
        if admin:
            db.refresh(admin)
        if user:
            db.refresh(user)
        else:
            user = db.query(User).filter(User.email == "user@webvault.io").first()

        # 3. Seed Default Project for standard user
        project = (
            db.query(Project).filter(Project.base_url == "https://example.com").first()
        )
        if not project:
            project = Project(
                id=uuid.uuid4(),
                user_id=user.id,
                name="Example Project",
                description="Default seeded project for scanning example.com",
                base_url="https://example.com",
                is_active=True,
            )
            db.add(project)
            print("Created default project: https://example.com")
        else:
            print("Default project already exists")

        db.commit()
        print("Database seeding completed successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed_db()
