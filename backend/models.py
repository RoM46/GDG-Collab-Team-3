from sqlalchemy import Column, String, Integer, Boolean, Enum, DateTime, ForeignKey, Index, Sequence
from sqlalchemy.orm import relationship
from db_init import Base
import enum
from datetime import datetime

shared_id_seq = Sequence("shared_id_seq")

class UserRole(enum.Enum):
    admin = "admin"
    user = "user"

class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.user)
    disabled = Column(Boolean, default=False)

    folders = relationship(
        "Folder",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    files = relationship(
        "File",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

class Folder(Base):
    __tablename__ = "folders"

    id = Column(Integer, shared_id_seq, primary_key=True, server_default=shared_id_seq.next_value())
    name = Column(String, nullable=False)
    path = Column(String, nullable=False)
    depth = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        index=True
    )

    user = relationship(
        "UserModel",
        back_populates="folders"
    )

    files = relationship(
        "File",
        back_populates="folder",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    __table_args__ = (
        Index("ix_user_path", "user_id", "path", unique=True),
    )

class File(Base):
    __tablename__ = "files"

    id = Column(Integer, shared_id_seq, primary_key=True, server_default=shared_id_seq.next_value())
    name = Column(String, nullable=False)
    parent_folder_id = Column(
        Integer, 
        ForeignKey("folders.id", ondelete="CASCADE"),
        index=True
    )
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        index=True
    )
    user = relationship(
        "UserModel",
        back_populates="files"
    )

    folder = relationship(
        "Folder",
        back_populates="files"
    )

    __table_args__ = (
        Index("ix_folder_name", "parent_folder_id", "name", unique=True),
    )
