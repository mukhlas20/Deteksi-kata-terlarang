import json
import os
import time
from datetime import datetime
from typing import List, Dict, Any, Tuple
from kmp_algorithm import KMPAlgorithm
from backtracking_solver import BacktrackingSolver
from config import get_all_forbidden_words, FORBIDDEN_WORDS, AUTO_RESPONSES

class ChatMessage:
    
    def __init__(self, sender: str, content: str, timestamp: datetime = None):
        self.sender = sender
        self.content = content
        self.timestamp = timestamp or datetime.now()
        self.contains_forbidden = False
        self.detected_words = []
        self.alternatives = []
        self.message_id = self._generate_id()
    
    def _generate_id(self) -> str:
        import hashlib
        data = f"{self.sender}{self.content}{self.timestamp.timestamp()}"
        return hashlib.md5(data.encode()).hexdigest()[:8]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "contains_forbidden": self.contains_forbidden,
            "detected_words": self.detected_words,
            "alternatives": self.alternatives
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChatMessage':
        message = cls(
            sender=data["sender"],
            content=data["content"],
            timestamp=datetime.fromisoformat(data["timestamp"])
        )
        message.message_id = data.get("message_id", message.message_id)
        message.contains_forbidden = data.get("contains_forbidden", False)
        message.detected_words = data.get("detected_words", [])
        message.alternatives = data.get("alternatives", [])
        return message
    
    def __str__(self) -> str:
        time_str = self.timestamp.strftime("%H:%M:%S")
        indicator = "⚠ " if self.contains_forbidden else "  "
        return f"[{time_str}] {indicator}[{self.sender}]: {self.content[:50]}{'...' if len(self.content) > 50 else ''}"

class WordManager:
    
    def __init__(self, forbidden_words: Dict[str, List[str]] = None):
        self.forbidden_words = forbidden_words or FORBIDDEN_WORDS
        self.word_stats = {}
        self._initialize_stats()
    
    def _initialize_stats(self):
        all_words = get_all_forbidden_words()
        for word in all_words:
            self.word_stats[word] = {
                "detected_count": 0,
                "last_detected": None,
                "category": self.get_category(word),
                "suggested_replacements": []
            }
    
    def get_category(self, word: str) -> str:
        for category, words in self.forbidden_words.items():
            if word in words:
                return category
        return "tidak_terkategori"
    
    def add_word(self, word: str, category: str = "ringan") -> bool:
        word_lower = word.lower().strip()
        
        if not word_lower:
            return False

        all_words = get_all_forbidden_words()
        if word_lower in all_words:
            return False

        if category not in self.forbidden_words:
            self.forbidden_words[category] = []
        
        self.forbidden_words[category].append(word_lower)
        
        self.word_stats[word_lower] = {
            "detected_count": 0,
            "last_detected": None,
            "category": category,
            "suggested_replacements": []
        }
        
        return True
    
    def remove_word(self, word: str) -> bool:

        word_lower = word.lower().strip()
        

        removed = False
        for category, words in self.forbidden_words.items():
            if word_lower in words:
                words.remove(word_lower)
                removed = True
        

        if word_lower in self.word_stats:
            del self.word_stats[word_lower]
        
        return removed
    
    def update_word_stats(self, word: str):

        if word in self.word_stats:
            self.word_stats[word]["detected_count"] += 1
            self.word_stats[word]["last_detected"] = datetime.now().isoformat()
    
    def get_all_words(self) -> List[str]:
        return get_all_forbidden_words()
    
    def get_words_by_category(self, category: str) -> List[str]:
        return self.forbidden_words.get(category, [])
    
    def get_categories(self) -> List[str]:
        return list(self.forbidden_words.keys())
    
    def get_word_statistics(self) -> Dict[str, Any]:
        total_detections = sum(
            stats["detected_count"] for stats in self.word_stats.values()
        )
        
        category_counts = {}
        for category in self.get_categories():
            words_in_category = self.get_words_by_category(category)
            count = sum(
                self.word_stats.get(word, {"detected_count": 0})["detected_count"]
                for word in words_in_category
            )
            category_counts[category] = count
        
        top_words = sorted(
            self.word_stats.items(),
            key=lambda x: x[1]["detected_count"],
            reverse=True
        )[:10]
        
        return {
            "total_words": len(self.get_all_words()),
            "total_detections": total_detections,
            "category_counts": category_counts,
            "top_words": [(word, stats["detected_count"]) for word, stats in top_words],
            "categories": self.get_categories()
        }
    
    def save_to_file(self, filename: str) -> bool:
        try:
            data = {
                "forbidden_words": self.forbidden_words,
                "word_stats": self.word_stats
            }
            
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error saving word list: {e}")
            return False
    
    def load_from_file(self, filename: str) -> bool:
        try:
            if not os.path.exists(filename):
                return False
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.forbidden_words = data.get("forbidden_words", FORBIDDEN_WORDS)
            self.word_stats = data.get("word_stats", {})
            
            return True
        except Exception as e:
            print(f"Error loading word list: {e}")
            return False

class ChatManager:
    
    def __init__(self, word_manager: WordManager = None):
        self.word_manager = word_manager or WordManager()
        self.messages: List[ChatMessage] = []
        self.users = set()
        self.kmp = KMPAlgorithm()
        self.backtracking_solver = BacktrackingSolver()
        
        self.statistics = {
            "total_messages": 0,
            "total_forbidden_detected": 0,
            "total_warnings": 0,
            "total_detection_time_ms": 0.0,
            "users": {},
            "start_time": datetime.now().isoformat()
        }
    
    def add_message(self, sender: str, content: str, 
                   case_sensitive: bool = False) -> Tuple[ChatMessage, Dict[str, Any]]:
        start_time = time.time()
        

        detection_result = self.detect_forbidden_words(content, case_sensitive)
        end_time = time.time()
        
        detection_time = (end_time - start_time) * 1000
        

        message = ChatMessage(sender, content)
        message.contains_forbidden = detection_result["detected"]
        message.detected_words = detection_result["words"]
        

        if detection_result["detected"]:
            alternatives = self.backtracking_solver.get_solutions_with_ratings(
                content, detection_result["words"]
            )
            message.alternatives = alternatives
        

        self.messages.append(message)
        

        self._update_statistics(sender, detection_result, detection_time)
        

        for word in detection_result["words"]:
            self.word_manager.update_word_stats(word)
        

        self.users.add(sender)
        

        detection_result["detection_time_ms"] = detection_time
        detection_result["alternatives_count"] = len(message.alternatives)
        
        return message, detection_result
    
    def detect_forbidden_words(self, text: str, 
                               case_sensitive: bool = False) -> Dict[str, Any]:
    
        all_forbidden_words = self.word_manager.get_all_words()
        
 
        found_words = []
        found_positions = {}
        
        for word in all_forbidden_words:
            positions = self.kmp.search(text, word, case_sensitive)
            if positions:
                found_words.append(word)
                found_positions[word] = positions
        
        return {
            "detected": len(found_words) > 0,
            "words": found_words,
            "positions": found_positions,
            "total_occurrences": sum(len(pos) for pos in found_positions.values())
        }
    
    def _update_statistics(self, sender: str, detection_result: Dict[str, Any], 
                          detection_time: float):
        self.statistics["total_messages"] += 1
        self.statistics["total_detection_time_ms"] += detection_time
        

        if sender not in self.statistics["users"]:
            self.statistics["users"][sender] = {
                "message_count": 0,
                "forbidden_count": 0,
                "warning_count": 0
            }
        
        self.statistics["users"][sender]["message_count"] += 1
        
        if detection_result["detected"]:
            self.statistics["total_forbidden_detected"] += detection_result["total_occurrences"]
            self.statistics["total_warnings"] += 1
            self.statistics["users"][sender]["forbidden_count"] += 1
            self.statistics["users"][sender]["warning_count"] += 1
    
    def get_messages(self, limit: int = None, sender: str = None, 
                    with_forbidden: bool = None) -> List[ChatMessage]:
        filtered = self.messages
        
        if sender:
            filtered = [msg for msg in filtered if msg.sender == sender]
        
        if with_forbidden is not None:
            filtered = [msg for msg in filtered if msg.contains_forbidden == with_forbidden]
        
        if limit:
            filtered = filtered[-limit:]
        
        return filtered
    
    def clear_chat(self):

        self.messages.clear()
        self.statistics["total_messages"] = 0
        self.statistics["total_forbidden_detected"] = 0
        self.statistics["total_warnings"] = 0
        self.statistics["total_detection_time_ms"] = 0.0

    
    def get_statistics(self) -> Dict[str, Any]:
        stats = self.statistics.copy()
        

        if stats["total_messages"] > 0:
            stats["avg_detection_time_ms"] = stats["total_detection_time_ms"] / stats["total_messages"]
            stats["forbidden_percentage"] = (stats["total_warnings"] / stats["total_messages"]) * 100
        else:
            stats["avg_detection_time_ms"] = 0.0
            stats["forbidden_percentage"] = 0.0
        

        start_time = datetime.fromisoformat(stats["start_time"])
        current_time = datetime.now()
        stats["session_duration"] = str(current_time - start_time)
        

        stats["word_statistics"] = self.word_manager.get_word_statistics()
        
        return stats
    
    def get_detection_report(self) -> Dict[str, Any]:
        report = {
            "total_analyzed": self.statistics["total_messages"],
            "messages_with_forbidden": self.statistics["total_warnings"],
            "total_occurrences": self.statistics["total_forbidden_detected"],
            "detection_performance": {
                "total_time_ms": self.statistics["total_detection_time_ms"],
                "avg_time_per_message": self.statistics.get("avg_detection_time_ms", 0.0)
            },
            "user_activity": {},
            "word_frequency": {}
        }
        

        for user, data in self.statistics["users"].items():
            total = data["message_count"]
            forbidden = data["forbidden_count"]
            percentage = (forbidden / total * 100) if total > 0 else 0
            
            report["user_activity"][user] = {
                "total_messages": total,
                "messages_with_forbidden": forbidden,
                "percentage": percentage
            }
        

        for message in self.messages:
            if message.detected_words:
                for word in message.detected_words:
                    if word not in report["word_frequency"]:
                        report["word_frequency"][word] = 0
                    report["word_frequency"][word] += 1
        

        report["word_frequency"] = dict(
            sorted(report["word_frequency"].items(), key=lambda x: x[1], reverse=True)
        )
        
        return report
    
    def save_chat_history(self, filename: str) -> bool:
        try:
            data = {
                "messages": [msg.to_dict() for msg in self.messages],
                "statistics": self.statistics,
                "users": list(self.users),
                "word_manager": {
                    "forbidden_words": self.word_manager.forbidden_words,
                    "word_stats": self.word_manager.word_stats
                },
                "saved_at": datetime.now().isoformat()
            }

            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error saving chat history: {e}")
            return False
    
    def load_chat_history(self, filename: str) -> bool:
        try:
            if not os.path.exists(filename):
                return False
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            

            self.messages = [ChatMessage.from_dict(msg_data) for msg_data in data.get("messages", [])]
            
            self.statistics = data.get("statistics", self.statistics)
            self.users = set(data.get("users", []))
            word_manager_data = data.get("word_manager", {})
            self.word_manager.forbidden_words = word_manager_data.get("forbidden_words", FORBIDDEN_WORDS)
            self.word_manager.word_stats = word_manager_data.get("word_stats", {})
            
            return True
        except Exception as e:
            print(f"Error loading chat history: {e}")
            return False
    
    def get_auto_response(self) -> str:
        import random
        return random.choice(AUTO_RESPONSES)
    
    def export_report(self, filename: str, format_type: str = "json") -> bool:
        try:
            report = self.get_detection_report()
            
            if format_type == "json":
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(report, f, indent=2, ensure_ascii=False)
            
            elif format_type == "txt":
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("LAPORAN DETEKSI KATA TERLARANG\n")
                    f.write("=" * 50 + "\n\n")
                    
                    f.write(f"Total pesan dianalisis: {report['total_analyzed']}\n")
                    f.write(f"Pesan dengan kata terlarang: {report['messages_with_forbidden']}\n")
                    f.write(f"Total kemunculan kata terlarang: {report['total_occurrences']}\n\n")
                    
                    f.write("PERFORMA DETEKSI:\n")
                    f.write(f"  Total waktu deteksi: {report['detection_performance']['total_time_ms']:.2f} ms\n")
                    f.write(f"  Rata-rata per pesan: {report['detection_performance']['avg_time_per_message']:.2f} ms\n\n")
                    
                    f.write("AKTIVITAS PENGGUNA:\n")
                    for user, data in report["user_activity"].items():
                        f.write(f"  {user}: {data['total_messages']} pesan ({data['messages_with_forbidden']} bermasalah, {data['percentage']:.1f}%)\n")
                    
                    f.write("\nKATA TERLARANG TERDETEKSI:\n")
                    for word, count in list(report["word_frequency"].items())[:20]:
                        f.write(f"  {word}: {count} kali\n")
            
            return True
        except Exception as e:
            print(f"Error exporting report: {e}")
            return False