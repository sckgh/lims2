import hashlib
import hmac
import json
import uuid
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from lims.config import settings
from lims.logging_config import get_logger
from lims.middleware.correlation import correlation_id_var
from lims.models.audit import AuditEvent

logger = get_logger(__name__)

class AuditService:
    """
    Append-only audit trail writer with HMAC-SHA256 signing and chain hashing.
    
    Satisfies:
    - JTBD-09-02: Indelible records, prevent amendment/loss of original
    - ISO 17025 §7.5.1: Records must be indelible
    - ALCOA+: Attributable, Contemporaneous, Original
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self._signing_key = settings.audit_signing_key.encode()

    async def log_event(
        self,
        event_type: str,
        actor_id: str,
        actor_role: str,
        resource_type: str,
        resource_id: str,
        action: str,
        previous_value: str | None = None,
        new_value: str | None = None,
        reason: str | None = None,
    ) -> AuditEvent:
        """Record an immutable audit event with cryptographic integrity."""
        
        event_id = uuid.uuid4()
        timestamp = datetime.now(timezone.utc)
        cid = correlation_id_var.get("") or str(uuid.uuid4())
        
        # Compute digital signature (HMAC-SHA256 of event content)
        signature_payload = json.dumps({
            "event_id": str(event_id),
            "timestamp": timestamp.isoformat(),
            "event_type": event_type,
            "actor_id": actor_id,
            "actor_role": actor_role,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "action": action,
            "previous_value": previous_value,
            "new_value": new_value,
            "reason": reason,
        }, sort_keys=True)
        
        digital_signature = hmac.new(
            self._signing_key, signature_payload.encode(), hashlib.sha256
        ).hexdigest()
        
        # Compute chain hash (SHA-256 linking to previous event)
        previous_hash = await self._get_last_chain_hash()
        chain_input = f"{event_id}{timestamp.isoformat()}{event_type}{actor_id}{action}{resource_id}{previous_hash}"
        chain_hash = hashlib.sha256(chain_input.encode()).hexdigest()
        
        event = AuditEvent(
            id=event_id,
            timestamp=timestamp,
            event_type=event_type,
            actor_id=actor_id,
            actor_role=actor_role,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            previous_value=previous_value,
            new_value=new_value,
            reason=reason,
            correlation_id=cid,
            digital_signature=digital_signature,
            chain_hash=chain_hash,
        )
        
        self.db.add(event)
        await self.db.flush()
        
        logger.info(
            "audit_event_recorded",
            event_type=event_type,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            actor_id=actor_id,
        )
        
        return event

    async def _get_last_chain_hash(self) -> str:
        """Get the chain_hash of the most recent audit event, or the genesis hash."""
        result = await self.db.execute(
            select(AuditEvent.chain_hash)
            .order_by(AuditEvent.timestamp.desc())
            .limit(1)
        )
        row = result.scalar_one_or_none()
        return row if row else settings.audit_genesis_hash

    async def verify_chain_integrity(self) -> tuple[bool, int, str]:
        """
        Verify the entire audit chain by recomputing all chain hashes.
        Returns (is_valid, events_checked, error_message).
        """
        result = await self.db.execute(
            select(AuditEvent).order_by(AuditEvent.timestamp.asc())
        )
        events = result.scalars().all()
        
        if not events:
            return True, 0, ""
        
        previous_hash = settings.audit_genesis_hash
        for i, event in enumerate(events):
            expected_input = f"{event.id}{event.timestamp.isoformat()}{event.event_type}{event.actor_id}{event.action}{event.resource_id}{previous_hash}"
            expected_hash = hashlib.sha256(expected_input.encode()).hexdigest()
            
            if event.chain_hash != expected_hash:
                msg = f"Chain integrity broken at event {i} (id={event.id})"
                logger.critical("audit_chain_integrity_failure", event_id=str(event.id), position=i)
                return False, i, msg
            
            previous_hash = event.chain_hash
        
        logger.info("audit_chain_integrity_verified", events_checked=len(events))
        return True, len(events), ""

    async def query_events(
        self,
        resource_type: str | None = None,
        resource_id: str | None = None,
        actor_id: str | None = None,
        event_type: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AuditEvent]:
        """Query audit events with filters."""
        stmt = select(AuditEvent)
        
        if resource_type:
            stmt = stmt.where(AuditEvent.resource_type == resource_type)
        if resource_id:
            stmt = stmt.where(AuditEvent.resource_id == resource_id)
        if actor_id:
            stmt = stmt.where(AuditEvent.actor_id == actor_id)
        if event_type:
            stmt = stmt.where(AuditEvent.event_type == event_type)
        if start_date:
            stmt = stmt.where(AuditEvent.timestamp >= start_date)
        if end_date:
            stmt = stmt.where(AuditEvent.timestamp <= end_date)
        
        stmt = stmt.order_by(AuditEvent.timestamp.desc()).limit(limit).offset(offset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
