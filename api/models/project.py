import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.db.session import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)  # upload | youtube
    source_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    source_file_path: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    clip_length: Mapped[str] = mapped_column(String(10), default="auto")  # 30 | 40 | 60 | auto
    status: Mapped[str] = mapped_column(String(20), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped["User"] = relationship("User", back_populates="projects")
    jobs: Mapped[list["Job"]] = relationship("Job", back_populates="project", lazy="dynamic")
    transcript: Mapped["Transcript | None"] = relationship("Transcript", back_populates="project", uselist=False)
    clips: Mapped[list["Clip"]] = relationship("Clip", back_populates="project", lazy="dynamic")
