import re
import datetime
import webbrowser
import subprocess
import platform
from typing import Dict, Any
from loguru import logger


class JarvisEngine:
    def __init__(self):
        self.context = {}
        self.user_name = "User"
        self.use_ai = True
        self.groq = None

        # Initialize Groq service
        try:
            from .groq_service import GroqService

            self.groq = GroqService()

            # Check if client initialized successfully
            if self.groq and self.groq.client:
                print("✅ JARVIS AI mode enabled with Groq")
                self.use_ai = True
            else:
                self.use_ai = False
                print("⚠️ JARVIS running in basic mode (no AI)")
        except Exception as e:
            self.use_ai = False
            print(f"⚠️ AI initialization failed: {e}")

    async def process_command(self, command: str) -> Dict[str, Any]:
        command = command.lower().strip()

        # Check for system commands first (faster, no AI needed)
        if any(word in command for word in ["hello", "hi", "hey"]):
            return self._greet()
        elif "time" in command and ("what" in command or "current" in command):
            return self._get_time()
        elif "date" in command:
            return self._get_date()
        elif "open" in command:
            return self._open_application(command)
        elif "search" in command or "google" in command:
            return self._search_web(command)
        elif "calculate" in command or "math" in command:
            return self._calculate(command)
        elif "remember" in command:
            return self._remember(command)
        elif "stop" in command or "exit" in command or "goodbye" in command:
            return self._stop()
        elif "ai mode" in command or "toggle ai" in command:
            return self._toggle_ai(command)
        elif "status" in command:
            return self._get_status()
        else:
            if self.use_ai and self.groq and self.groq.client:
                return await self._ai_response(command)
            else:
                return self._default_response()

    def _get_status(self):
        return {
            "reply": f"AI Mode: {'Enabled' if self.use_ai else 'Disabled'}. Groq Client: {'Available' if self.groq and self.groq.client else 'Not Available'}",
            "action_taken": "status_check",
            "confidence": 1.0,
            "is_success": True,
        }

    def _toggle_ai(self, command: str):
        if "on" in command or "enable" in command:
            if self.groq and self.groq.client:
                self.use_ai = True
                return {
                    "reply": "AI mode activated. I'm now using advanced intelligence for complex queries.",
                    "action_taken": "ai_enabled",
                    "confidence": 1.0,
                    "is_success": True,
                }
            else:
                return {
                    "reply": "Cannot enable AI mode. API key not configured or Groq service unavailable. Please check your .env file.",
                    "action_taken": "ai_failed",
                    "confidence": 0.5,
                    "is_success": False,
                }
        else:
            self.use_ai = False
            return {
                "reply": "AI mode deactivated. I'll only handle basic commands now.",
                "action_taken": "ai_disabled",
                "confidence": 1.0,
                "is_success": True,
            }

    async def _ai_response(self, command: str) -> Dict[str, Any]:
        """Get intelligent response from Groq AI"""
        try:
            # Get context from memory
            context = self.context.get("memory", "")

            # Process with Groq
            ai_response = await self.groq.process_command(command, context)

            return {
                "reply": ai_response,
                "action_taken": "ai_response",
                "confidence": 0.95,
                "is_success": True,
            }
        except Exception as e:
            print(f"AI Error: {e}")
            return {
                "reply": "I'm having trouble with my AI processing. Let me try basic mode. What would you like?",
                "action_taken": "ai_error",
                "confidence": 0.3,
                "is_success": False,
            }

    def _greet(self):
        hour = datetime.datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 18:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"

        ai_status = " with AI capabilities" if self.use_ai else " in basic mode"
        logger.error(ai_status)
        return {
            "reply": f"{greeting} Sir! How can I assist you today?{ai_status}",
            "action_taken": "greeting",
            "confidence": 1.0,
            "is_success": True,
        }

    def _get_time(self):
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        return {
            "reply": f"The time is {current_time}",
            "action_taken": "time_query",
            "confidence": 1.0,
            "is_success": True,
        }

    def _get_date(self):
        current_date = datetime.datetime.now().strftime("%B %d, %Y")
        return {
            "reply": f"Today is {current_date}",
            "action_taken": "date_query",
            "confidence": 1.0,
            "is_success": True,
        }

    def _open_application(self, command: str):
        app_map = {
            "notepad": "notepad.exe" if platform.system() == "Windows" else "gedit",
            "calculator": (
                "calc" if platform.system() == "Windows" else "gnome-calculator"
            ),
            "browser": (
                "start chrome" if platform.system() == "Windows" else "google-chrome"
            ),
            "chrome": (
                "start chrome" if platform.system() == "Windows" else "google-chrome"
            ),
        }

        for app_name, app_cmd in app_map.items():
            if app_name in command:
                try:
                    subprocess.Popen(app_cmd, shell=True)
                    return {
                        "reply": f"Opening {app_name} sir",
                        "action_taken": f"open_{app_name}",
                        "confidence": 1.0,
                        "is_success": True,
                    }
                except:
                    return {
                        "reply": f"Sorry, couldn't open {app_name}",
                        "action_taken": "failed",
                        "confidence": 0.5,
                        "is_success": False,
                    }

        return self._default_response()

    def _search_web(self, command: str):
        query = (
            command.replace("search", "")
            .replace("google", "")
            .replace("for", "")
            .strip()
        )
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return {
                "reply": f"Searching Google for {query}",
                "action_taken": "web_search",
                "confidence": 1.0,
                "is_success": True,
            }
        return self._default_response()

    def _calculate(self, command: str):
        try:
            # Extract mathematical expression
            match = re.search(r"calculate (.+)", command)
            if not match:
                match = re.search(r"math (.+)", command)

            if match:
                expression = match.group(1)
                # Remove any unsafe characters
                if re.match(r"^[\d\s\+\-\*\/\(\)\.]+$", expression):
                    result = eval(expression)
                    return {
                        "reply": f"The answer is {result}",
                        "action_taken": "calculation",
                        "confidence": 1.0,
                        "is_success": True,
                    }
        except:
            pass

        return self._default_response()

    def _remember(self, command: str):
        memory = command.replace("remember", "").strip()
        if memory:
            self.context["memory"] = memory
            return {
                "reply": f"I'll remember that: {memory}",
                "action_taken": "memory_store",
                "confidence": 1.0,
                "is_success": True,
            }
        return self._default_response()

    def _stop(self):
        return {
            "reply": "Goodbye Sir! I'll be here when you need me.",
            "action_taken": "exit",
            "confidence": 1.0,
            "is_success": True,
        }

    def _default_response(self):
        ai_hint = (
            " Try saying 'enable AI mode' to activate advanced features."
            if not self.use_ai
            else ""
        )
        return {
            "reply": f"I'm jarvis!{ai_hint}",
            "action_taken": "unknown",
            "confidence": 0.2,
            "is_success": True,
        }
