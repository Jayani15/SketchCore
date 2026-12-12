import uuid
import json
from typing import Dict, Any, List, Optional
from app.database.session import get_db
from app.services.rag_engine import RagEngine

def list_conversations(user_id: str) -> List[Dict[str, Any]]:
    with get_db() as conn:
        return conn.execute("""
            SELECT cc.*, 
                   (SELECT COUNT(*) FROM chat_messages cm WHERE cm.conversation_id = cc.id) as message_count
            FROM chat_conversations cc
            WHERE cc.user_id = ?
            ORDER BY cc.created_at DESC;
        """, (user_id,)).fetchall()

def create_conversation(user_id: str, title: str = "Design Mentoring Session") -> Dict[str, Any]:
    conv_id = str(uuid.uuid4())
    with get_db() as conn:
        conn.execute("""
            INSERT INTO chat_conversations (id, user_id, title)
            VALUES (?, ?, ?);
        """, (conv_id, user_id, title))
        
        # Add welcome mentor message
        welcome_id = str(uuid.uuid4())
        welcome_text = "Hello! I am your **PrepFaster UCEED Mentor**. I can help explain syllabus topics, reason through practice questions, and plan your drawing practice. For official dates, eligibility and exam notices, always check the UCEED website. What would you like to study today?"
        conn.execute("""
            INSERT INTO chat_messages (id, conversation_id, sender, content)
            VALUES (?, ?, 'mentor', ?);
        """, (welcome_id, conv_id, welcome_text))

        return {"id": conv_id, "title": title}

def get_conversation_messages(conversation_id: str, user_id: str) -> List[Dict[str, Any]]:
    with get_db() as conn:
        conv = conn.execute("SELECT * FROM chat_conversations WHERE id = ? AND user_id = ?;", (conversation_id, user_id)).fetchone()
        if not conv:
            return []
        messages = conn.execute("""
            SELECT * FROM chat_messages WHERE conversation_id = ? ORDER BY created_at ASC;
        """, (conversation_id,)).fetchall()
        
        res = []
        for m in messages:
            m_dict = dict(m)
            m_dict["citations"] = json.loads(m["citations_json"]) if m["citations_json"] else []
            res.append(m_dict)
        return res

def send_chat_message(conversation_id: str, user_id: str, message_text: str, exam_filter: Optional[str] = None) -> Dict[str, Any]:
    with get_db() as conn:
        conv = conn.execute("SELECT * FROM chat_conversations WHERE id = ? AND user_id = ?;", (conversation_id, user_id)).fetchone()
        if not conv:
            return {"error": "Conversation not found"}

        # 1. Record user message
        user_msg_id = str(uuid.uuid4())
        conn.execute("""
            INSERT INTO chat_messages (id, conversation_id, sender, content)
            VALUES (?, ?, 'user', ?);
        """, (user_msg_id, conversation_id, message_text))

        # 2. Invoke RAG pipeline
        rag_output = RagEngine.answer_query(message_text, exam_filter=exam_filter)

        # 3. Record mentor reply
        mentor_msg_id = str(uuid.uuid4())
        citations_json = json.dumps(rag_output.get("citations", []))
        conn.execute("""
            INSERT INTO chat_messages (id, conversation_id, sender, content, citations_json)
            VALUES (?, ?, 'mentor', ?, ?);
        """, (mentor_msg_id, conversation_id, rag_output["answer"], citations_json))

        return {
            "user_message_id": user_msg_id,
            "mentor_message": {
                "id": mentor_msg_id,
                "sender": "mentor",
                "content": rag_output["answer"],
                "citations": rag_output.get("citations", []),
                "is_grounded": rag_output.get("is_grounded", True)
            }
        }
