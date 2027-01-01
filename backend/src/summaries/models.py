from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Enum, ForeignKey, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.models import Base
from src.summaries.constants import SummaryStatus


class Summary(Base):
    __tablename__ = "summary"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    transcription_id: Mapped[UUID] = mapped_column(
        ForeignKey("transcription.id", ondelete="CASCADE"), index=True
    )
    status: Mapped[SummaryStatus] = mapped_column(
        Enum(
            SummaryStatus,
            name="status",
            native_enum=False,
            create_constraint=True,
            length=20,
            values_callable=lambda statuses: [status.value for status in statuses],
        )
    )
    model: Mapped[str]
    chunks_total: Mapped[int]
    # Hechos de cada trozo ya leído: un reintento sigue desde ahí en vez de partir de cero.
    facts: Mapped[list] = mapped_column(JSONB)
    content: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    error: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
