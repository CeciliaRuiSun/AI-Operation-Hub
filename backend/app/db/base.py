from app.models.agent_run import AgentRun
from app.models.analysis import AnalysisFile
from app.models.conversation import Conversation, Message
from app.models.document import Document, DocumentChunk
from app.models.supply_chain import Inventory, PurchaseOrder, Shipment, Supplier
from app.models.user import User

# Importing these models here registers their table metadata with SQLAlchemy.
# Alembic uses the same metadata when generating and applying migrations.
__all__ = [
    "AgentRun",
    "AnalysisFile",
    "Conversation",
    "Document",
    "DocumentChunk",
    "Inventory",
    "Message",
    "PurchaseOrder",
    "Shipment",
    "Supplier",
    "User",
]
