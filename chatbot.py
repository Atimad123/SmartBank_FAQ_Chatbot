"""
chatbot.py
--------------------------------------------------------
SmartBank FAQ Chatbot

Semantic Search
using Sentence Transformers
+ Cosine Similarity
+ Gemini (Fallback)

Author:
Atimad BEL CAID
"""

import json
import os
from typing import List, Dict

from embedding_model import EmbeddingModel
from gemini_service import ask_gemini

from config import (
    FAQ_FILE,
    EMBEDDINGS_FILE,
    EMBEDDING_MODEL,
    SIMILARITY_THRESHOLD,
    TOP_K,
    MAX_HISTORY,
    ENABLE_GEMINI,
    SHOW_TOP_MATCHES,
    SHOW_SIMILARITY_SCORE,
    LOGGING,
    BOT_NAME
)


class BankFAQChatbot:
    """
    SmartBank FAQ Chatbot.

    Workflow

    User Question
          │
          ▼
    Sentence Transformer
          │
          ▼
    Cosine Similarity
          │
          ▼
      Top-K FAQ
          │
     score >= threshold ?
        │            │
       Yes          No
        │            │
        ▼            ▼
    FAQ Answer    Gemini
    """

    def __init__(
        self,
        faq_file: str = FAQ_FILE,
        similarity_threshold: float = SIMILARITY_THRESHOLD
    ):

        self.faq_file = faq_file
        self.similarity_threshold = similarity_threshold

        # FAQ storage
        self.questions: List[str] = []
        self.answers: List[str] = []
        self.categories: List[str] = []

        # Conversation history
        self.history = []

        # Embedding engine
        self.embedding_engine = EmbeddingModel(
            model_name=EMBEDDING_MODEL,
            cache_file=EMBEDDINGS_FILE
        )

        print("=" * 70)
        print(" SMARTBANK FAQ CHATBOT ")
        print("=" * 70)

        self.load_faq()

    # =====================================================
    # Load FAQ
    # =====================================================

    def load_faq(self):

        if not os.path.exists(self.faq_file):
            raise FileNotFoundError(
                f"{self.faq_file} not found."
            )

        print("\nLoading FAQ knowledge base...")

        with open(
            self.faq_file,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        self.questions.clear()
        self.answers.clear()
        self.categories.clear()

        for item in data:

            self.questions.append(
                item["question"]
            )

            self.answers.append(
                item["answer"]
            )

            self.categories.append(
                item.get(
                    "category",
                    "General"
                )
            )

        print(f"{len(self.questions)} FAQs loaded.")

        self._load_embeddings()

    # =====================================================
    # Load Embeddings
    # =====================================================

    def _load_embeddings(self):

        print("\nLoading embeddings...")

        cache_loaded = self.embedding_engine.load_embeddings()

        rebuild = False

        if not cache_loaded:

            rebuild = True

        else:

            if len(self.embedding_engine.embeddings) != len(self.questions):

                rebuild = True

        if rebuild:

            print("Building embeddings...")

            self.embedding_engine.build_embeddings(
                self.questions
            )

            self.embedding_engine.save_embeddings()

            print("Embeddings created successfully.")

        else:

            print("Embedding cache loaded.")

    # =====================================================
    # Conversation History
    # =====================================================

    def add_history(
        self,
        role: str,
        message: str
    ):

        self.history.append({
            "role": role,
            "content": message
        })

        if len(self.history) > MAX_HISTORY:

            self.history.pop(0)

    def clear_history(self):

        self.history.clear()

    def get_history(self):

        return self.history

    # =====================================================
    # Semantic Search
    # =====================================================

    def retrieve(
        self,
        user_question: str,
        top_k: int = TOP_K
    ) -> List[Dict]:
        """
        Retrieve the top-k most relevant FAQs.

        Returns
        -------
        List[Dict]
        """

        results = self.embedding_engine.search(
            query=user_question,
            top_k=top_k
        )

        retrieved = []

        for index, similarity in results:

            retrieved.append({

                "index": index,

                "category": self.categories[index],

                "question": self.questions[index],

                "answer": self.answers[index],

                "similarity": float(similarity)

            })

        return retrieved

    # =====================================================
    # Best Match
    # =====================================================

    def best_match(
        self,
        user_question: str
    ) -> Dict:
        """
        Return the best FAQ match.
        """

        matches = self.retrieve(
            user_question,
            top_k=1
        )

        if not matches:
            return None

        return matches[0]

    # =====================================================
    # Retrieve Top 3
    # =====================================================

    def retrieve_top3(
        self,
        user_question: str
    ) -> List[Dict]:

        return self.retrieve(
            user_question,
            top_k=3
        )

    # =====================================================
    # Retrieve Top 5
    # =====================================================

    def retrieve_top5(
        self,
        user_question: str
    ) -> List[Dict]:

        return self.retrieve(
            user_question,
            top_k=5
        )

    # =====================================================
    # Confidence
    # =====================================================

    def is_confident(
        self,
        similarity: float
    ) -> bool:
        """
        Check whether similarity exceeds threshold.
        """

        return similarity >= self.similarity_threshold

    # =====================================================
    # Related Questions
    # =====================================================

    def get_related_questions(
        self,
        user_question: str,
        limit: int = 3
    ) -> List[str]:
        """
        Return only the similar questions.
        """

        retrieved = self.retrieve(
            user_question,
            top_k=limit
        )

        return [
            faq["question"]
            for faq in retrieved
        ]

    # =====================================================
    # Display Search Results
    # =====================================================

    def print_results(
        self,
        user_question: str,
        retrieved: List[Dict]
    ):
        """
        Print semantic search results.
        """

        if not LOGGING:
            return

        print()
        print("=" * 70)
        print("USER QUESTION")
        print("=" * 70)
        print(user_question)
        print()

        print("TOP MATCHES")
        print("-" * 70)

        for i, faq in enumerate(retrieved, start=1):

            print(f"[{i}]")

            print(f"Category   : {faq['category']}")

            print(f"Similarity : {faq['similarity']:.4f}")

            print(f"Question   : {faq['question']}")

            print()

        if retrieved:

            print("-" * 70)

            print(
                "Best similarity : "
                f"{retrieved[0]['similarity']:.4f}"
            )

            print(
                "Threshold       : "
                f"{self.similarity_threshold:.2f}"
            )

        print("=" * 70)

    # =====================================================
    # Build Context for Gemini (RAG) - AMÉLIORÉ
    # =====================================================

    def build_context(
        self,
        retrieved: List[Dict],
        user_question: str = None
    ) -> str:
        """
        Build a rich textual context from the retrieved FAQs.
        This context will be sent to Gemini for better responses.
        """
        context = []

        # Add user question context
        if user_question:
            context.append("USER QUESTION:")
            context.append(user_question)
            context.append("=" * 60)

        context.append("RELEVANT FAQ ENTRIES FROM KNOWLEDGE BASE:")
        context.append("")

        # Add retrieved FAQs with clear structure
        for i, faq in enumerate(retrieved, start=1):
            context.append(f"--- FAQ {i} ---")
            context.append(f"Category: {faq['category']}")
            context.append(f"Question: {faq['question']}")
            context.append(f"Answer: {faq['answer']}")
            context.append("")

        # Add guidance for Gemini
        context.append("=" * 60)
        context.append("INSTRUCTIONS FOR RESPONSE:")
        context.append("1. Use the FAQ information above to answer the user's question.")
        context.append("2. If the exact answer is not in the FAQ, use your general banking knowledge.")
        context.append("3. Provide a clear, professional, and helpful response.")
        context.append("4. If appropriate, suggest which documents, steps, or procedures are needed.")
        context.append("5. If you cannot answer, politely say so and suggest contacting customer support.")
        context.append("6. Keep the response concise but informative.")

        return "\n".join(context)

    # =====================================================
    # Main Response
    # =====================================================

    def get_response(
        self,
        user_question: str
    ) -> Dict:
        """
        Main chatbot function.

        Workflow

        User Question
                ↓
        Semantic Search
                ↓
        Top-K FAQs
                ↓
        High similarity?
             ↓          ↓
            Yes         No
             ↓          ↓
          FAQ       Gemini
        """

        user_question = user_question.strip()

        if user_question == "":

            return {
                "answer": "Please enter a question.",
                "source": "system",
                "similarity": 0.0,
                "category": "",
                "related_questions": []
            }

        # Save user message
        self.add_history(
            "user",
            user_question
        )

        # Retrieve top FAQs
        retrieved = self.retrieve(
            user_question,
            top_k=TOP_K
        )

        if len(retrieved) == 0:

            return {
                "answer": "Knowledge base is empty.",
                "source": "system",
                "similarity": 0.0,
                "category": "",
                "related_questions": []
            }

        if SHOW_TOP_MATCHES:
            self.print_results(
                user_question,
                retrieved
            )

        best = retrieved[0]

        similarity = best["similarity"]

        # =================================================
        # High confidence - Return FAQ answer directly
        # =================================================

        if self.is_confident(similarity):

            if LOGGING:

                print("\nReturning FAQ answer.")

            answer = best["answer"]

            self.add_history(
                "assistant",
                answer
            )

            return {

                "answer": answer,

                "source": "faq",

                "similarity": similarity,

                "category": best["category"],

                "matched_question": best["question"],

                "related_questions": [
                    faq["question"]
                    for faq in retrieved[1:]
                ]

            }

        # =================================================
        # Low confidence - Call Gemini with rich context
        # =================================================

        if LOGGING:

            print("\nLow confidence.")
            print(f"Similarity: {similarity:.4f}")
            print("Calling Gemini...")

        # Build rich context with user question
        context = self.build_context(
            retrieved=retrieved,
            user_question=user_question
        )

        if ENABLE_GEMINI:

            answer = ask_gemini(

                user_question=user_question,

                context=context

            )

            self.add_history(
                "assistant",
                answer
            )

            return {

                "answer": answer,

                "source": "gemini",

                "similarity": similarity,

                "category": "AI",

                "matched_question": best["question"],

                "related_questions": [
                    faq["question"]
                    for faq in retrieved
                ]

            }

        # =================================================
        # Gemini disabled - Return fallback
        # =================================================

        fallback = (
            "I'm sorry, I couldn't find enough "
            "information in the knowledge base.\n\n"
            "Please try rephrasing your question or "
            "contact our customer support for assistance."
        )

        self.add_history(
            "assistant",
            fallback
        )

        return {

            "answer": fallback,

            "source": "fallback",

            "similarity": similarity,

            "category": "",

            "matched_question": "",

            "related_questions": [
                faq["question"]
                for faq in retrieved
            ]

        }

    # =====================================================
    # Statistics
    # =====================================================

    def statistics(self):
        """
        Display chatbot statistics.
        """

        print("\n" + "=" * 70)
        print("SMARTBANK CHATBOT STATISTICS")
        print("=" * 70)

        print(f"FAQs loaded          : {len(self.questions)}")
        print(f"Embedding model      : {EMBEDDING_MODEL}")
        print(f"Similarity threshold : {self.similarity_threshold}")
        print(f"Top-K retrieval      : {TOP_K}")
        print(f"Gemini enabled       : {ENABLE_GEMINI}")

        if (
            hasattr(self.embedding_engine, "embeddings")
            and self.embedding_engine.embeddings is not None
        ):
            print(
                f"Embedding dimension  : "
                f"{self.embedding_engine.embeddings.shape[1]}"
            )

        print("=" * 70)

    # =====================================================
    # Add FAQ
    # =====================================================

    def add_faq(
        self,
        question: str,
        answer: str,
        category: str = "General"
    ):
        """
        Add a new FAQ entry.
        """

        self.questions.append(question)
        self.answers.append(answer)
        self.categories.append(category)

        print("\nNew FAQ added.")

        self.rebuild_embeddings()

    # =====================================================
    # Rebuild Embeddings
    # =====================================================

    def rebuild_embeddings(self):
        """
        Recompute embeddings for every FAQ.
        """

        print("\nRebuilding embeddings...")

        self.embedding_engine.build_embeddings(
            self.questions
        )

        self.embedding_engine.save_embeddings()

        print("Embeddings rebuilt successfully.")

    # =====================================================
    # Save FAQ
    # =====================================================

    def save_faq(self):
        """
        Save FAQ database.
        """

        data = []

        for category, question, answer in zip(
            self.categories,
            self.questions,
            self.answers
        ):

            data.append({

                "category": category,

                "question": question,

                "answer": answer

            })

        with open(
            self.faq_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("FAQ saved.")

    # =====================================================
    # Reload
    # =====================================================

    def reload(self):
        """
        Reload FAQ and embeddings.
        """

        print("\nReloading chatbot...")

        self.load_faq()

        print("Reload completed.")

    # =====================================================
    # Length
    # =====================================================

    def __len__(self):

        return len(self.questions)

    # =====================================================
    # Representation
    # =====================================================

    def __repr__(self):

        return (
            f"BankFAQChatbot("
            f"faq={len(self.questions)}, "
            f"threshold={self.similarity_threshold}, "
            f"model='{EMBEDDING_MODEL}')"
        )

    # =====================================================
    # TEST
    # =====================================================

if __name__ == "__main__":

    chatbot = BankFAQChatbot()

    chatbot.statistics()

    print("\nType 'exit' to quit.\n")

    while True:

        question = input("You : ").strip()

        if question.lower() in [
            "exit",
            "quit",
            "bye"
        ]:
            print("\nGoodbye!")
            break

        result = chatbot.get_response(question)

        print("\n" + "=" * 70)
        print(BOT_NAME)
        print("=" * 70)

        print("Answer :")
        print(result["answer"])

        print("\nSource :", result["source"])

        print(
            "Similarity :",
            f"{result['similarity']:.4f}"
        )

        print("Category :", result["category"])

        if result.get("matched_question"):

            print(
                "\nMatched FAQ :",
                result["matched_question"]
            )

        if result.get("related_questions"):

            print("\nRelated questions:")

            for q in result["related_questions"]:

                print(f" • {q}")

        print("=" * 70)