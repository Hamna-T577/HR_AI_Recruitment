import json
import os
from typing import Dict, List, Optional
from datetime import datetime
import uuid

CHATS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "data",
    "chats.json"
)


def _ensure_data_dir():
    """Ensure the data directory exists."""
    data_dir = os.path.dirname(CHATS_FILE)
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)


def _load_chats() -> Dict:
    """Load all chats from JSON file."""
    _ensure_data_dir()
    
    if not os.path.exists(CHATS_FILE):
        return {}
    
    try:
        with open(CHATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def _save_chats(chats: Dict):
    """Save all chats to JSON file."""
    _ensure_data_dir()
    
    with open(CHATS_FILE, "w", encoding="utf-8") as f:
        json.dump(chats, f, indent=2, ensure_ascii=False)


def get_empty_draft() -> Dict:
    """Return an empty draft structure."""
    return {
        "title": "",
        "company_name": "",
        "location": "",
        "salary_range": "",
        "experience_years": "",
        "employment_type": "",
        "required_skills": [],
        "generated_jd": "",
        "research_data": {},
        "research_summary": "",
        "suggested_skills": [],
        "suggested_salary": "",
        "jd_summary": "",
        "jd_responsibilities": "",
        "jd_requirements": "",
        "jd_benefits": "",
        "jd_generated": False,
        "job_saved": False,
        "jd_generated": False,
        "job_saved": False,
        "job_id": None
    }


class ChatService:
    """
    Service for managing chat conversations.
    Currently uses local JSON storage.
    Can be migrated to Supabase later without changing the interface.
    """

    @staticmethod
    def create_chat(chat_id: Optional[str] = None) -> Dict:
        """
        Create a new chat conversation.
        Returns the chat data with a new or provided chat_id.
        """
        if not chat_id:
            chat_id = str(uuid.uuid4())
        
        chats = _load_chats()
        
        chat_data = {
            "chat_id": chat_id,
            "title": "New Job",
            "messages": [],
            "draft": get_empty_draft(),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        chats[chat_id] = chat_data
        _save_chats(chats)
        
        return chat_data

    @staticmethod
    def get_chat(chat_id: str) -> Optional[Dict]:
        """
        Get a chat by its ID.
        Returns None if not found.
        """
        chats = _load_chats()
        return chats.get(chat_id)

    @staticmethod
    def update_chat(
        chat_id: str,
        messages: Optional[List] = None,
        draft: Optional[Dict] = None,
        title: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Update a chat's messages, draft, or title.
        Returns the updated chat data.
        """
        chats = _load_chats()
        
        if chat_id not in chats:
            return None
        
        chat = chats[chat_id]
        
        if messages is not None:
            chat["messages"] = messages
        
        if draft is not None:
            chat["draft"] = draft
        
        if title is not None:
            chat["title"] = title
        
        chat["updated_at"] = datetime.now().isoformat()
        
        _save_chats(chats)
        
        return chat

    @staticmethod
    def add_message(
        chat_id: str,
        role: str,
        content: str
    ) -> Optional[Dict]:
        """
        Add a message to a chat.
        Returns the updated chat data.
        """
        chats = _load_chats()
        
        if chat_id not in chats:
            return None
        
        chat = chats[chat_id]
        
        chat["messages"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        chat["updated_at"] = datetime.now().isoformat()
        
        _save_chats(chats)
        
        return chat

    @staticmethod
    def update_draft(chat_id: str, draft: Dict) -> Optional[Dict]:
        """
        Update the draft for a chat.
        Returns the updated chat data.
        """
        return ChatService.update_chat(chat_id, draft=draft)

    @staticmethod
    def update_title(chat_id: str, title: str) -> Optional[Dict]:
        """
        Update the title for a chat.
        Returns the updated chat data.
        """
        return ChatService.update_chat(chat_id, title=title)

    @staticmethod
    def list_chats() -> List[Dict]:
        """
        List all chats, sorted by updated_at descending.
        Returns a list of chat summaries.
        """
        chats = _load_chats()
        
        chat_list = []
        for chat_id, chat_data in chats.items():
            chat_list.append({
                "chat_id": chat_id,
                "title": chat_data.get("title", "New Job"),
                "created_at": chat_data.get("created_at"),
                "updated_at": chat_data.get("updated_at"),
                "jd_generated": chat_data.get("draft", {}).get("jd_generated", False)
            })
        
        # Sort by updated_at descending
        chat_list.sort(
            key=lambda x: x.get("updated_at", ""),
            reverse=True
        )
        
        return chat_list

    @staticmethod
    def delete_chat(chat_id: str) -> bool:
        """
        Delete a chat by its ID.
        Returns True if deleted, False if not found.
        """
        chats = _load_chats()
        
        if chat_id not in chats:
            return False
        
        del chats[chat_id]
        _save_chats(chats)
        
        return True

    @staticmethod
    def get_draft(chat_id: str) -> Optional[Dict]:
        """
        Get the draft for a specific chat.
        Returns None if chat not found.
        """
        chat = ChatService.get_chat(chat_id)
        
        if not chat:
            return None
        
        return chat.get("draft", get_empty_draft())

    @staticmethod
    def auto_generate_title(chat_id: str, first_message: str) -> str:
        """
        Auto-generate a title from the first user message or draft title.
        """
        chat = ChatService.get_chat(chat_id)
        
        if not chat:
            return "New Job"
        
        draft = chat.get("draft", {})
        
        # Use draft title if available
        if draft.get("title"):
            title = draft["title"]
            ChatService.update_title(chat_id, title)
            return title
        
        # Otherwise use first few words of first message
        if first_message:
            words = first_message.split()[:5]
            title = " ".join(words)
            if len(title) > 30:
                title = title[:30] + "..."
            ChatService.update_title(chat_id, title)
            return title
        
        return "New Job"
    
    @staticmethod
    def mark_job_saved(chat_id: str, job_id: str):

        chats = _load_chats()

        if chat_id not in chats:
            return False

        chats[chat_id]["draft"]["job_saved"] = True
        chats[chat_id]["draft"]["job_id"] = job_id

        chats[chat_id]["updated_at"] = datetime.now().isoformat()

        _save_chats(chats)

        return True
