import os
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Tuple, List, Dict, Any

from sqlalchemy import (
    create_engine, Column, Integer, String, Float,
    DateTime, ForeignKey, Boolean, Text, func, desc,
    event, text
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, scoped_session
from sqlalchemy.pool import NullPool

# ─── Database URL ────────────────────────────────────────────────────────────
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///estamp_app.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False, "timeout": 30} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    poolclass=NullPool if DATABASE_URL.startswith("sqlite") else None,
)

if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA busy_timeout=30000;")
        cursor.execute("PRAGMA synchronous=NORMAL;")
        cursor.close()

SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))
Base = declarative_base()



MAX_FAILED_ATTEMPTS = 5

# ─── Models ──────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    username        = Column(String(100), unique=True, index=True, nullable=False)
    password_hash   = Column(String(256), nullable=False)
    salt            = Column(String(64), nullable=False)
    is_admin        = Column(Boolean, default=False, nullable=False)
    is_active       = Column(Boolean, default=True, nullable=False)
    last_login      = Column(DateTime, nullable=True)
    login_count     = Column(Integer, default=0, nullable=False)
    failed_attempts = Column(Integer, default=0, nullable=False)
    created_at      = Column(DateTime, default=datetime.utcnow)

    extractions     = relationship("ExtractionHistory", back_populates="user",
                                   cascade="all, delete-orphan",
                                   foreign_keys="ExtractionHistory.user_id")
    audit_actions   = relationship("AuditLog", back_populates="admin",
                                   foreign_keys="AuditLog.admin_id")


class ExtractionHistory(Base):
    __tablename__ = "extraction_history"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    filename    = Column(String(255), nullable=False)
    total_pages = Column(Integer, nullable=False)
    found_count = Column(Integer, default=0)
    created_at  = Column(DateTime, default=datetime.utcnow)

    user  = relationship("User", back_populates="extractions", foreign_keys=[user_id])
    items = relationship("ExtractionItem", back_populates="history",
                         cascade="all, delete-orphan")


class ExtractionItem(Base):
    __tablename__ = "extraction_items"

    id                 = Column(Integer, primary_key=True, index=True)
    history_id         = Column(Integer, ForeignKey("extraction_history.id"),
                                nullable=False, index=True)
    page_number        = Column(Integer, nullable=False)
    certificate_number = Column(String(100), default="")
    confidence         = Column(Float, default=0.0)
    method             = Column(String(100), default="")
    status             = Column(String(100), default="")

    history = relationship("ExtractionHistory", back_populates="items")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id             = Column(Integer, primary_key=True, index=True)
    admin_id       = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action         = Column(Text, nullable=False)
    created_at     = Column(DateTime, default=datetime.utcnow)

    admin = relationship("User", back_populates="audit_actions",
                         foreign_keys=[admin_id])


class PlatformSettings(Base):
    """Stores platform-wide settings such as the hashed admin setup key."""
    __tablename__ = "platform_settings"

    id            = Column(Integer, primary_key=True)
    setting_key   = Column(String(100), unique=True, nullable=False)
    setting_value = Column(Text, nullable=False)
    updated_at    = Column(DateTime, default=datetime.utcnow)


# ─── Setup ───────────────────────────────────────────────────────────────────

def init_db(default_admin_user: str = "admin", default_admin_pass: str = "admin123"):
    """Create all tables if they do not exist and ensure default admin exists."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin_exists = db.query(User).filter(User.is_admin == True).first()
        if not admin_exists:
            pwd_hash, salt = hash_password(default_admin_pass)
            admin = User(
                username=default_admin_user,
                password_hash=pwd_hash,
                salt=salt,
                is_admin=True,
                is_active=True,
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()
        SessionLocal.remove()


# ─── Password Helpers ────────────────────────────────────────────────────────

def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    if not salt:
        salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return key.hex(), salt


# ─── Platform Setup Functions ─────────────────────────────────────────────────

def is_platform_setup_done() -> bool:
    """Returns True if the platform has been set up (at least one admin exists and setup key is saved)."""
    db = SessionLocal()
    try:
        admin_exists = db.query(User).filter(User.is_admin == True).first()
        key_exists = db.query(PlatformSettings).filter(
            PlatformSettings.setting_key == "admin_setup_key_hash"
        ).first()
        return bool(admin_exists and key_exists)
    finally:
        db.close()


def complete_first_time_setup(admin_username: str, admin_password: str, setup_key: str) -> Tuple[bool, str]:
    """
    One-time platform setup: creates the first admin account and stores
    the admin setup secret key (hashed) in the database.
    """
    admin_username = admin_username.strip()
    setup_key = setup_key.strip()

    if len(admin_username) < 3:
        return False, "Admin username must be at least 3 characters."
    if len(admin_password) < 6:
        return False, "Admin password must be at least 6 characters."
    if len(setup_key) < 6:
        return False, "Master Secret Key must be at least 6 characters."

    db = SessionLocal()
    try:
        # Double-check setup hasn't been done
        if db.query(User).filter(User.is_admin == True).first():
            return False, "Platform is already set up. Please sign in."

        # Create admin user
        pwd_hash, salt = hash_password(admin_password)
        admin = User(username=admin_username, password_hash=pwd_hash,
                     salt=salt, is_admin=True, is_active=True)
        db.add(admin)

        # Store hashed setup key in platform_settings
        key_hash, key_salt = hash_password(setup_key)
        db.add(PlatformSettings(
            setting_key="admin_setup_key_hash",
            setting_value=f"{key_hash}:{key_salt}"
        ))
        db.commit()
        return True, f"✅ Platform setup complete! Admin account '{admin_username}' created. You can now sign in."
    except Exception as e:
        db.rollback()
        return False, f"Setup error: {e}"
    finally:
        db.close()


def verify_setup_key(setup_key: str) -> bool:
    """Verifies the provided setup key against the stored hashed version."""
    db = SessionLocal()
    try:
        row = db.query(PlatformSettings).filter(
            PlatformSettings.setting_key == "admin_setup_key_hash"
        ).first()
        if not row:
            return False
        stored_hash, salt = row.setting_value.split(":", 1)
        candidate_hash, _ = hash_password(setup_key, salt)
        return secrets.compare_digest(candidate_hash, stored_hash)
    finally:
        db.close()


def change_setup_key(admin_id: int, old_key: str, new_key: str) -> Tuple[bool, str]:
    """Allows an admin to update the master setup secret key."""
    if not verify_setup_key(old_key):
        return False, "Current secret key is incorrect."
    if len(new_key.strip()) < 6:
        return False, "New key must be at least 6 characters."
    db = SessionLocal()
    try:
        row = db.query(PlatformSettings).filter(
            PlatformSettings.setting_key == "admin_setup_key_hash"
        ).first()
        key_hash, key_salt = hash_password(new_key.strip())
        row.setting_value = f"{key_hash}:{key_salt}"
        row.updated_at = datetime.utcnow()
        db.add(AuditLog(admin_id=admin_id, action="Admin changed the platform master setup key"))
        db.commit()
        return True, "Master Secret Key updated successfully."
    except Exception as e:
        db.rollback()
        return False, f"Error: {e}"
    finally:
        db.close()



# ─── Auth Functions ───────────────────────────────────────────────────────────

def register_user(username: str, password: str) -> Tuple[bool, str]:
    username = username.strip()
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    db = SessionLocal()
    try:
        if db.query(User).filter(User.username.ilike(username)).first():
            return False, "Username already exists. Please choose another."

        pwd_hash, salt = hash_password(password)
        # Regular user creation is always standard (non-admin)
        user = User(username=username, password_hash=pwd_hash, salt=salt,
                    is_admin=False)
        db.add(user)
        db.commit()
        return True, "Account created successfully! You can now log in."
    except Exception as e:
        db.rollback()
        return False, f"Registration error: {e}"
    finally:
        db.close()


def ensure_admin_exists(admin_username: str = "admin", admin_password: str = "admin123"):
    """Compatibility alias to ensure database and admin setup status."""
    pass


def register_admin_account(username: str, password: str) -> Tuple[bool, str]:
    """Registers a new administrator account directly."""
    username = username.strip()
    if len(username) < 3:
        return False, "Admin username must be at least 3 characters."
    if len(password) < 6:
        return False, "Admin password must be at least 6 characters."

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username.ilike(username)).first()
        if existing:
            if not existing.is_admin:
                existing.is_admin = True
                db.commit()
                return True, f"User '{username}' was upgraded to Administrator! You can now sign in."
            else:
                return False, "This administrator account already exists. Please sign in."

        pwd_hash, salt = hash_password(password)
        admin = User(username=username, password_hash=pwd_hash, salt=salt, is_admin=True, is_active=True)
        db.add(admin)
        db.commit()
        return True, f"Admin account '{username}' created successfully! You can now sign in."
    except Exception as e:
        db.rollback()
        return False, f"Error creating admin: {e}"
    finally:
        db.close()


def register_admin_user(username: str, password: str, setup_key: str = "") -> Tuple[bool, str]:
    """Backward compatible alias."""
    return register_admin_account(username, password)


def authenticate_user(username: str, password: str) -> Tuple[Optional[Dict], str]:
    username = username.strip()
    if not username or not password:
        return None, "Please enter both username and password."

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username.ilike(username)).first()
        if not user:
            return None, "Invalid username or password."

        # Check lockout
        if user.failed_attempts >= MAX_FAILED_ATTEMPTS:
            return None, (
                f"Account locked after {MAX_FAILED_ATTEMPTS} failed attempts. "
                "Please contact an administrator to unlock your account."
            )

        # Check active
        if not user.is_active:
            return None, "Your account has been deactivated. Contact an administrator."

        expected_hash, _ = hash_password(password, user.salt)
        if secrets.compare_digest(expected_hash, user.password_hash):
            # Successful login
            user.last_login      = datetime.utcnow()
            user.login_count     = (user.login_count or 0) + 1
            user.failed_attempts = 0
            db.commit()
            return {
                "id":         user.id,
                "username":   user.username,
                "is_admin":   user.is_admin,
                "created_at": user.created_at,
            }, "Login successful."
        else:
            user.failed_attempts = (user.failed_attempts or 0) + 1
            db.commit()
            remaining = MAX_FAILED_ATTEMPTS - user.failed_attempts
            if remaining <= 0:
                return None, (
                    f"Account locked after {MAX_FAILED_ATTEMPTS} failed attempts. "
                    "Contact an administrator to unlock."
                )
            return None, f"Invalid password. {remaining} attempt(s) remaining before lockout."
    except Exception as e:
        db.rollback()
        return None, f"Authentication error: {e}"
    finally:
        db.close()
        SessionLocal.remove()



# ─── Extraction Functions ─────────────────────────────────────────────────────

def detect_duplicates(records: List[Dict]) -> List[Dict]:
    """Flag duplicate certificate numbers within a batch."""
    seen: Dict[str, int] = {}
    for r in records:
        cert = r.get("Certificate Number", "")
        if cert:
            seen[cert] = seen.get(cert, 0) + 1
    for r in records:
        cert = r.get("Certificate Number", "")
        if cert and seen.get(cert, 0) > 1:
            r["Status"] = "DUPLICATE"
    return records


def save_extraction_job(user_id: int, filename: str, total_pages: int,
                        records: List[Dict]) -> Optional[int]:
    db = SessionLocal()
    try:
        found_count = sum(1 for r in records if r.get("Certificate Number"))
        history = ExtractionHistory(user_id=user_id, filename=filename,
                                    total_pages=total_pages, found_count=found_count)
        db.add(history)
        db.flush()

        for r in records:
            db.add(ExtractionItem(
                history_id         = history.id,
                page_number        = r.get("Page", 0),
                certificate_number = r.get("Certificate Number", "") or "",
                confidence         = float(r.get("Confidence", 0.0)),
                method             = str(r.get("Method", "")),
                status             = str(r.get("Status", "")),
            ))
        db.commit()
        return history.id
    except Exception as e:
        db.rollback()
        print(f"Error saving extraction job: {e}")
        return None
    finally:
        db.close()


def get_user_history(user_id: int, search: str = "") -> List[Dict]:
    db = SessionLocal()
    try:
        q = (db.query(ExtractionHistory)
               .filter(ExtractionHistory.user_id == user_id))
        if search:
            q = q.filter(ExtractionHistory.filename.ilike(f"%{search}%"))
        records = q.order_by(desc(ExtractionHistory.created_at)).all()
        return [
            {
                "id":          r.id,
                "filename":    r.filename,
                "total_pages": r.total_pages,
                "found_count": r.found_count,
                "created_at":  r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else "",
            }
            for r in records
        ]
    finally:
        db.close()


def get_job_details(job_id: int, user_id: int) -> Optional[List[Dict]]:
    db = SessionLocal()
    try:
        history = (db.query(ExtractionHistory)
                     .filter(ExtractionHistory.id == job_id,
                             ExtractionHistory.user_id == user_id)
                     .first())
        if not history:
            return None
        items = (db.query(ExtractionItem)
                   .filter(ExtractionItem.history_id == job_id)
                   .order_by(ExtractionItem.page_number)
                   .all())
        return [
            {
                "Page":               item.page_number,
                "Certificate Number": item.certificate_number,
                "Confidence":         item.confidence,
                "Method":             item.method,
                "Status":             item.status,
            }
            for item in items
        ]
    finally:
        db.close()


def delete_extraction_job(job_id: int, user_id: int) -> Tuple[bool, str]:
    db = SessionLocal()
    try:
        history = (db.query(ExtractionHistory)
                     .filter(ExtractionHistory.id == job_id,
                             ExtractionHistory.user_id == user_id)
                     .first())
        if not history:
            return False, "Job not found or access denied."
        db.delete(history)
        db.commit()
        return True, "Job deleted successfully."
    except Exception as e:
        db.rollback()
        return False, f"Error deleting job: {e}"
    finally:
        db.close()


# ─── Admin Functions ──────────────────────────────────────────────────────────

def get_platform_stats() -> Dict[str, Any]:
    db = SessionLocal()
    try:
        total_users       = db.query(func.count(User.id)).scalar() or 0
        active_users      = db.query(func.count(User.id)).filter(User.is_active == True).scalar() or 0
        locked_users      = db.query(func.count(User.id)).filter(
                                User.failed_attempts >= MAX_FAILED_ATTEMPTS).scalar() or 0
        total_jobs        = db.query(func.count(ExtractionHistory.id)).scalar() or 0
        total_pages       = db.query(func.coalesce(func.sum(ExtractionHistory.total_pages), 0)).scalar() or 0
        total_certs_found = db.query(func.coalesce(func.sum(ExtractionHistory.found_count), 0)).scalar() or 0
        return {
            "total_users":       total_users,
            "active_users":      active_users,
            "locked_users":      locked_users,
            "total_jobs":        total_jobs,
            "total_pages":       total_pages,
            "total_certs_found": total_certs_found,
        }
    finally:
        db.close()
        SessionLocal.remove()


def get_all_certificates_master(user_id: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    Returns all extracted certificate items.
    If user_id is provided, returns all certificates extracted by that user.
    If user_id is None, returns all certificates extracted across the entire platform.
    """
    db = SessionLocal()
    try:
        q = (db.query(
                ExtractionItem.id,
                ExtractionHistory.id.label("job_id"),
                User.username.label("user"),
                ExtractionHistory.filename,
                ExtractionItem.page_number,
                ExtractionItem.certificate_number,
                ExtractionItem.confidence,
                ExtractionItem.method,
                ExtractionItem.status,
                ExtractionHistory.created_at,
            )
            .join(ExtractionHistory, ExtractionHistory.id == ExtractionItem.history_id)
            .join(User, User.id == ExtractionHistory.user_id)
        )
        if user_id is not None:
            q = q.filter(ExtractionHistory.user_id == user_id)

        rows = q.order_by(desc(ExtractionHistory.created_at), ExtractionItem.page_number).all()

        return [
            {
                "Job ID":             r.job_id,
                "Uploaded By":        r.user,
                "Filename":           r.filename,
                "Page":               r.page_number,
                "Certificate Number": r.certificate_number,
                "Confidence (%)":     r.confidence,
                "Method":             r.method,
                "Status":             r.status,
                "Date (UTC)":         r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else "",
            }
            for r in rows
        ]
    finally:
        db.close()
        SessionLocal.remove()



def get_all_users_admin() -> List[Dict]:
    db = SessionLocal()
    try:
        users = db.query(User).order_by(User.id).all()
        result = []
        for u in users:
            job_count = (db.query(func.count(ExtractionHistory.id))
                           .filter(ExtractionHistory.user_id == u.id)
                           .scalar() or 0)
            cert_count = (db.query(func.coalesce(func.sum(ExtractionHistory.found_count), 0))
                            .filter(ExtractionHistory.user_id == u.id)
                            .scalar() or 0)
            result.append({
                "id":              u.id,
                "username":        u.username,
                "is_admin":        u.is_admin,
                "is_active":       u.is_active,
                "locked":          u.failed_attempts >= MAX_FAILED_ATTEMPTS,
                "login_count":     u.login_count or 0,
                "last_login":      u.last_login.strftime("%Y-%m-%d %H:%M") if u.last_login else "Never",
                "jobs":            job_count,
                "certs_found":     cert_count,
                "registered":      u.created_at.strftime("%Y-%m-%d") if u.created_at else "",
            })
        return result
    finally:
        db.close()


def get_daily_extraction_trend(days: int = 30) -> List[Dict]:
    db = SessionLocal()
    try:
        since = datetime.utcnow() - timedelta(days=days)
        rows = (db.query(
                    func.date(ExtractionHistory.created_at).label("date"),
                    func.count(ExtractionHistory.id).label("jobs"),
                    func.coalesce(func.sum(ExtractionHistory.found_count), 0).label("certs"),
                )
                .filter(ExtractionHistory.created_at >= since)
                .group_by(func.date(ExtractionHistory.created_at))
                .order_by(func.date(ExtractionHistory.created_at))
                .all())
        return [{"date": str(r.date), "jobs": r.jobs, "certs": r.certs} for r in rows]
    finally:
        db.close()


def get_top_users(n: int = 10) -> List[Dict]:
    db = SessionLocal()
    try:
        rows = (db.query(
                    User.username,
                    func.count(ExtractionHistory.id).label("jobs"),
                    func.coalesce(func.sum(ExtractionHistory.found_count), 0).label("certs"),
                )
                .join(ExtractionHistory, ExtractionHistory.user_id == User.id, isouter=True)
                .group_by(User.id, User.username)
                .order_by(desc("certs"))
                .limit(n)
                .all())
        return [{"username": r.username, "jobs": r.jobs, "certs": r.certs} for r in rows]
    finally:
        db.close()


def get_recent_activity(n: int = 20) -> List[Dict]:
    db = SessionLocal()
    try:
        rows = (db.query(
                    ExtractionHistory.id,
                    User.username,
                    ExtractionHistory.filename,
                    ExtractionHistory.total_pages,
                    ExtractionHistory.found_count,
                    ExtractionHistory.created_at,
                )
                .join(User, User.id == ExtractionHistory.user_id)
                .order_by(desc(ExtractionHistory.created_at))
                .limit(n)
                .all())
        return [
            {
                "Job #":       r.id,
                "User":        r.username,
                "File":        r.filename,
                "Pages":       r.total_pages,
                "Certs Found": r.found_count,
                "Date (UTC)":  r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else "",
            }
            for r in rows
        ]
    finally:
        db.close()


def toggle_user_active(admin_id: int, target_user_id: int) -> Tuple[bool, str]:
    db = SessionLocal()
    try:
        target = db.query(User).filter(User.id == target_user_id).first()
        if not target:
            return False, "User not found."
        if target.is_admin:
            return False, "Cannot deactivate another admin account."
        target.is_active = not target.is_active
        action = "activated" if target.is_active else "deactivated"
        db.add(AuditLog(admin_id=admin_id, target_user_id=target_user_id,
                        action=f"Admin {action} user '{target.username}'"))
        db.commit()
        return True, f"User '{target.username}' has been {action}."
    except Exception as e:
        db.rollback()
        return False, f"Error: {e}"
    finally:
        db.close()


def unlock_user(admin_id: int, target_user_id: int) -> Tuple[bool, str]:
    db = SessionLocal()
    try:
        target = db.query(User).filter(User.id == target_user_id).first()
        if not target:
            return False, "User not found."
        target.failed_attempts = 0
        db.add(AuditLog(admin_id=admin_id, target_user_id=target_user_id,
                        action=f"Admin unlocked account for user '{target.username}'"))
        db.commit()
        return True, f"User '{target.username}' has been unlocked."
    except Exception as e:
        db.rollback()
        return False, f"Error: {e}"
    finally:
        db.close()


def toggle_admin_role(admin_id: int, target_user_id: int) -> Tuple[bool, str]:
    """Allows an existing admin to grant or revoke admin privileges for another user."""
    db = SessionLocal()
    try:
        target = db.query(User).filter(User.id == target_user_id).first()
        if not target:
            return False, "User not found."
        if target.id == admin_id:
            return False, "You cannot modify your own admin status."

        target.is_admin = not target.is_admin
        action = "granted Admin privileges to" if target.is_admin else "revoked Admin privileges from"
        db.add(AuditLog(admin_id=admin_id, target_user_id=target_user_id,
                        action=f"Admin {action} user '{target.username}'"))
        db.commit()
        status_str = "promoted to Administrator" if target.is_admin else "changed to Standard User"
        return True, f"User '{target.username}' has been {status_str}."
    except Exception as e:
        db.rollback()
        return False, f"Error: {e}"
    finally:
        db.close()


def delete_user_by_admin(admin_id: int, target_user_id: int) -> Tuple[bool, str]:
    """Permanently deletes a user and all their associated extractions/data."""
    db = SessionLocal()
    try:
        target = db.query(User).filter(User.id == target_user_id).first()
        if not target:
            return False, "User not found."

        username = target.username
        # Delete user (cascades to all extractions and extraction items)
        db.delete(target)
        db.add(AuditLog(admin_id=admin_id, action=f"Admin deleted user account '{username}' (ID: {target_user_id})"))
        db.commit()
        return True, f"User '{username}' and all associated data were permanently deleted."
    except Exception as e:
        db.rollback()
        return False, f"Error deleting user: {e}"
    finally:
        db.close()


def delete_own_account(user_id: int) -> Tuple[bool, str]:
    """Allows any logged in user (including an admin) to delete their own account."""
    db = SessionLocal()
    try:
        target = db.query(User).filter(User.id == user_id).first()
        if not target:
            return False, "Account not found."

        username = target.username
        db.delete(target)
        db.commit()
        return True, f"Your account '{username}' was successfully deleted."
    except Exception as e:
        db.rollback()
        return False, f"Error deleting account: {e}"
    finally:
        db.close()


def get_table_records(table_name: str) -> List[Dict[str, Any]]:
    """Retrieves all raw records from any platform table for direct database inspection."""
    allowed = ["users", "extraction_history", "extraction_items", "audit_log", "platform_settings"]
    if table_name not in allowed:
        return []
    try:
        with engine.connect() as conn:
            result = conn.execute(text(f"SELECT * FROM {table_name} ORDER BY id DESC"))
            columns = result.keys()
            rows = [dict(zip(columns, row)) for row in result.fetchall()]
            return rows
    except Exception as e:
        print(f"Error fetching table {table_name}: {e}")
        return []


def delete_table_record(table_name: str, record_id: int) -> Tuple[bool, str]:
    """Directly deletes a specific record from any database table by ID."""
    allowed = ["users", "extraction_history", "extraction_items", "audit_log", "platform_settings"]
    if table_name not in allowed:
        return False, "Invalid table name."

    if table_name == "users":
        # If deleting a user via raw table tool, call ORM so relations cascade
        return delete_own_account(record_id)

    try:
        with engine.begin() as conn:
            conn.execute(text(f"DELETE FROM {table_name} WHERE id = :id"), {"id": record_id})
        return True, f"Record ID #{record_id} deleted successfully from '{table_name}'."
    except Exception as e:
        return False, f"Error deleting record: {e}"



def clear_audit_log(admin_id: int) -> Tuple[bool, str]:
    """Clears all audit log entries."""
    db = SessionLocal()
    try:
        db.query(AuditLog).delete()
        db.commit()
        return True, "Audit log has been completely cleared."
    except Exception as e:
        db.rollback()
        return False, f"Error clearing audit log: {e}"
    finally:
        db.close()
        SessionLocal.remove()


def get_audit_log(limit: int = 50) -> List[Dict]:
    db = SessionLocal()
    try:
        rows = (db.query(AuditLog)
                  .order_by(desc(AuditLog.created_at))
                  .limit(limit)
                  .all())
        return [
            {
                "Time (UTC)":    r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else "",
                "Admin ID":      r.admin_id,
                "Action":        r.action,
                "Target User ID": r.target_user_id or "—",
            }
            for r in rows
        ]
    finally:
        db.close()
        SessionLocal.remove()


