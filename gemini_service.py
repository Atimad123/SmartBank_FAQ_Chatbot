"""
gemini_service.py
----------------------------------------------------
Gemini Service for SmartBank FAQ Chatbot

Uses Google Gemini to generate natural answers
when semantic similarity is below the threshold.

Author:
Atimad BEL CAID
"""

import google.generativeai as genai

from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    SYSTEM_PROMPT,
    ENABLE_GEMINI
)


class GeminiService:
    """
    Wrapper around Google Gemini.
    """

    def __init__(self):

        if not ENABLE_GEMINI:
            self.enabled = False
            print("Gemini is disabled.")
            return

        if GEMINI_API_KEY is None or GEMINI_API_KEY.strip() == "":
            print("WARNING: GEMINI_API_KEY not found in .env")
            self.enabled = False
            return

        try:
            genai.configure(api_key=GEMINI_API_KEY)

            self.model = genai.GenerativeModel(
                GEMINI_MODEL,
                generation_config={
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "max_output_tokens": 600,
                }
            )

            self.enabled = True
            print(f"Gemini initialized with model: {GEMINI_MODEL}")

        except Exception as e:
            print(f"Error initializing Gemini: {e}")
            self.enabled = False

    # -------------------------------------------------

    def build_prompt(
        self,
        question: str,
        context: str
    ) -> str:
        """
        Build the prompt sent to Gemini.
        """

        prompt = f"""
{SYSTEM_PROMPT}

=====================================================
BANK KNOWLEDGE BASE
=====================================================

{context}

=====================================================
USER QUESTION
=====================================================

{question}

=====================================================
RESPONSE GUIDELINES
=====================================================

1. Answer using information from the knowledge base when possible.
2. If the knowledge base doesn't contain the exact information, use your general banking knowledge to provide a helpful answer.
3. For questions about documents, be specific about what documents are typically required.
4. Mention any important details like validity periods, fees, or conditions.
5. If the user asks a vague question, provide the most relevant information and suggest they specify their need.
6. Be professional, clear, and customer-friendly.
7. If you cannot answer at all, politely say so and suggest contacting SmartBank support.

REMEMBER: You are SmartBank's AI assistant. Provide helpful, accurate banking information.
"""

        return prompt

    # -------------------------------------------------

    def generate(
        self,
        question: str,
        context: str
    ) -> str:
        """
        Generate response with Gemini.
        """

        if not self.enabled:
            return (
                "Gemini is currently unavailable. "
                "Please try again later or contact customer support."
            )

        prompt = self.build_prompt(
            question,
            context
        )

        try:

            response = self.model.generate_content(
                prompt
            )

            if response.text:

                return response.text.strip()

            return (
                "I couldn't generate a response. "
                "Please try rephrasing your question."
            )

        except Exception as e:

            print(f"Gemini API error: {e}")

            return (
                "Sorry, I encountered an error while generating a response. "
                "Please try again later."
            )


# =======================================================
# Singleton
# =======================================================

gemini = GeminiService()


# =======================================================
# Helper Function
# =======================================================

def ask_gemini(
    user_question: str,
    context: str
) -> str:
    """
    Simple wrapper used by chatbot.py
    """

    return gemini.generate(
        user_question,
        context
    )


# =======================================================
# TEST
# =======================================================

if __name__ == "__main__":

    context = """
USER QUESTION:
What documents do I need?

============================================================
RELEVANT FAQ ENTRIES FROM KNOWLEDGE BASE:

--- FAQ 1 ---
Category: Account Notifications
Question: How do I enable transaction alerts?
Answer: Enable notifications in online or mobile banking settings.

--- FAQ 2 ---
Category: Account Notifications
Question: Can I customize my alerts?
Answer: Yes, you can choose which events trigger notifications.

--- FAQ 3 ---
Category: ATM Services
Question: Can I withdraw cash abroad?
Answer: Yes, if your card supports international ATM withdrawals.

============================================================
INSTRUCTIONS FOR RESPONSE:
1. Use the FAQ information above to answer the user's question.
2. If the exact answer is not in the FAQ, use your general banking knowledge.
3. Provide a clear, professional, and helpful response.
4. If appropriate, suggest which documents, steps, or procedures are needed.
5. If you cannot answer, politely say so and suggest contacting customer support.
6. Keep the response concise but informative.
"""

    question = "Which document I need?"

    answer = ask_gemini(
        question,
        context
    )

    print()
    print("=" * 70)
    print("GEMINI RESPONSE")
    print("=" * 70)
    print(answer)
    print("=" * 70)