"""Authentication service"""
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from app.models import User, UserRole, AuditLog
from app.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Session serializer
serializer = URLSafeTimedSerializer(settings.secret_key)


def hash_password(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def create_user(db: Session, username: str, password: str, role: UserRole = UserRole.VIEWER) -> User:
    """Create a new user"""
    user = User(
        username=username,
        password_hash=hash_password(password),
        role=role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Audit log
    log = AuditLog(
        actor="system",
        action="CREATE_USER",
        entity_type="User",
        entity_id=user.id,
        details=f"Created user {username} with role {role.value}"
    )
    db.add(log)
    db.commit()
    
    return user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authenticate a user"""
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Get user by username"""
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID"""
    return db.query(User).filter(User.id == user_id).first()


def create_session_token(username: str) -> str:
    """Create a session token"""
    return serializer.dumps({"username": username, "created_at": datetime.utcnow().isoformat()})


def verify_session_token(token: str, max_age: int = None) -> Optional[str]:
    """Verify session token and return username"""
    if max_age is None:
        max_age = settings.session_expire_minutes * 60
    try:
        data = serializer.loads(token, max_age=max_age)
        return data.get("username")
    except (BadSignature, SignatureExpired):
        return None


def create_default_admin(db: Session) -> None:
    """Create default admin user if not exists"""
    admin = get_user_by_username(db, settings.default_admin_username)
    if not admin:
        create_user(
            db,
            username=settings.default_admin_username,
            password=settings.default_admin_password,
            role=UserRole.ADMIN
        )
        print(f"Default admin user created: {settings.default_admin_username}")
