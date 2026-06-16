import re
import random
from difflib import SequenceMatcher

# -------------------------------------------------------
# FAQ data - pretend this is for an ed-tech product
# you can change this to any product/service you want
# -------------------------------------------------------
FAQ_DATA = {
    "pricing": {
        "patterns": ["price", "cost", "fee", "charges", "how much", "payment", "subscription", "plan", "pricing", "pay"],
        "responses": [
            "We have 3 plans:\n  - Basic: Free (5 courses)\n  - Pro: ₹499/month (unlimited courses)\n  - Team: ₹999/month (team of 5)\nYou can upgrade anytime from your dashboard.",
            "Our pricing starts at Free! For full access, Pro plan is just ₹499/month. We also offer yearly plans with 30% discount."
        ]
    },
    "refund": {
        "patterns": ["refund", "money back", "cancel", "return", "cancellation", "get money", "reimburse"],
        "responses": [
            "We offer a 7-day money-back guarantee. If you're not happy, just email support@learnhub.com within 7 days of purchase.",
            "You can cancel anytime. For refunds, we have a 7-day refund policy. Contact our support team and we'll process it within 3-5 business days."
        ]
    },
    "courses": {
        "patterns": ["course", "subject", "topic", "learn", "study", "syllabus", "content", "module", "what do you offer", "available"],
        "responses": [
            "We offer courses in:\n  - Web Development (HTML, CSS, JS, React)\n  - Data Science & ML\n  - Android Development\n  - Cloud Computing (AWS, Azure)\n  - DSA & Competitive Programming\nNew courses added every month!",
            "Currently we have 200+ courses across tech, design, and business. Browse all at learnhub.com/courses"
        ]
    },
    "certificate": {
        "patterns": ["certificate", "certification", "proof", "credential", "completion", "verify"],
        "responses": [
            "Yes! You get a verified certificate after completing a course and passing the final quiz. It can be shared directly on LinkedIn.",
            "Certificates are auto-generated once you finish 100% of the course content. You can download PDF or share the link."
        ]
    },
    "login": {
        "patterns": ["login", "sign in", "log in", "password", "forgot", "account", "sign up", "register", "signup"],
        "responses": [
            "You can login at learnhub.com/login using email or Google. Forgot password? Click 'Forgot Password' on the login page and we'll send a reset link.",
            "To create an account, go to learnhub.com/signup. It's free and takes less than a minute!"
        ]
    },
    "support": {
        "patterns": ["help", "support", "contact", "reach", "problem", "issue", "stuck", "assist", "team", "human"],
        "responses": [
            "You can reach our support team at:\n  - Email: support@learnhub.com\n  - Live Chat: Available 9am–9pm IST\n  - Phone: 1800-123-4567 (toll free)",
            "For quick help, use the Live Chat button on our site. For detailed issues, email support@learnhub.com - we reply within 24 hours."
        ]
    },
    "mobile": {
        "patterns": ["app", "mobile", "android", "iphone", "ios", "phone", "download", "play store", "app store"],
        "responses": [
            "Yes we have a mobile app! Download LearnHub from Google Play Store or Apple App Store. All your courses sync automatically.",
            "Our Android and iOS apps are free to download. Search 'LearnHub' on your app store."
        ]
    },
    "offline": {
        "patterns": ["offline", "download video", "without internet", "no internet", "download course"],
        "responses": [
            "Pro and Team plan users can download videos for offline viewing in the mobile app. Basic plan doesn't have offline access."
        ]
    },
    "duration": {
        "patterns": ["duration", "how long", "time", "complete", "finish", "hours", "validity"],
        "responses": [
            "Course durations vary — from 5 hours to 40+ hours. Once enrolled, you have lifetime access, so learn at your own pace!"
        ]
    },
    "language": {
        "patterns": ["language", "hindi", "english", "regional", "subtitle", "translated"],
        "responses": [
            "Most courses are in English, but we have 50+ courses in Hindi too. English courses have Hindi subtitles available."
        ]
    }
}

# small talk responses
GREETINGS = ["hello", "hi", "hey", "hii", "good morning", "good evening", "what's up", "sup", "namaste"]
FAREWELLS = ["bye", "goodbye", "see you", "thanks", "thank you", "ok bye", "exit", "quit"]
CONFUSED = ["i don't understand", "what", "huh", "?", "not sure", "idk"]

GREETING_REPLIES = [
    "Hey! How can I help you today? 😊",
    "Hi there! Ask me anything about LearnHub.",
    "Hello! What would you like to know?",
    "Namaste! How can I assist you?"
]

FAREWELL_REPLIES = [
    "Thanks for chatting! Have a great day! 👋",
    "Goodbye! Feel free to come back anytime.",
    "Take care! Hope I was helpful 😊"
]

DEFAULT_REPLIES = [
    "Hmm, I'm not sure about that. You can contact support at support@learnhub.com",
    "I didn't quite get that. Could you rephrase? Or type 'help' to see what I can answer.",
    "That's a bit outside my knowledge. Try contacting our support team for detailed help!"
]


def similarity_score(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def preprocess(text):
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    return text


def detect_intent(user_input):
    cleaned = preprocess(user_input)
    words = cleaned.split()
    
    # check greetings
    for word in words:
        if word in GREETINGS:
            return "greeting", 1.0
    
    # check farewell
    for word in words:
        if word in FAREWELLS:
            return "farewell", 1.0
    
    best_intent = None
    best_score = 0.0
    
    for intent, data in FAQ_DATA.items():
        patterns = data["patterns"]
        
        # direct keyword match
        for pattern in patterns:
            if pattern in cleaned:
                score = 1.0
                if score > best_score:
                    best_score = score
                    best_intent = intent
                    break
        
        # fuzzy word match - check each word against patterns
        for word in words:
            for pattern in patterns:
                sim = similarity_score(word, pattern)
                if sim > 0.82 and sim > best_score:
                    best_score = sim
                    best_intent = intent
    
    return best_intent, best_score


def get_response(user_input):
    intent, confidence = detect_intent(user_input)
    
    if intent == "greeting":
        return random.choice(GREETING_REPLIES)
    
    if intent == "farewell":
        return random.choice(FAREWELL_REPLIES)
    
    if intent and confidence > 0.5:
        responses = FAQ_DATA[intent]["responses"]
        return random.choice(responses)
    
    # fallback
    return random.choice(DEFAULT_REPLIES)


def show_menu():
    print("\nYou can ask me about:")
    topics = list(FAQ_DATA.keys())
    for i, t in enumerate(topics):
        print(f"  {i+1}. {t.capitalize()}")
    print("\nType your question below.\n")


def run_chatbot():
    print("="*55)
    print("       LearnHub FAQ Chatbot 🤖")
    print("="*55)
    print("Hi! I'm here to answer your questions about LearnHub.")
    print("Type 'menu' to see topics, or 'quit' to exit.\n")
    
    chat_history = []
    
    while True:
        try:
            user_input = input("You: ").strip()
        except KeyboardInterrupt:
            print("\nBot: Goodbye! 👋")
            break
        
        if not user_input:
            continue
        
        if user_input.lower() == "menu":
            show_menu()
            continue
        
        if user_input.lower() in ["quit", "exit"]:
            print("Bot: Thanks for using LearnHub FAQ bot. Goodbye! 👋")
            break
        
        response = get_response(user_input)
        print(f"\nBot: {response}\n")
        
        # save history
        chat_history.append({
            "user": user_input,
            "bot": response
        })
    
    # show session summary
    if chat_history:
        print(f"\n[Session ended. {len(chat_history)} messages exchanged.]")


# for testing without interactive mode
def test_chatbot():
    print("="*55)
    print("   CHATBOT TEST - Running sample queries")
    print("="*55)
    
    test_queries = [
        "hi",
        "what courses do you have?",
        "how much does it cost",
        "can i get a refund",
        "do you have a mobile app",
        "i forgot my password",
        "give me certificate after completion?",
        "can i watch offline",
        "contact support please",
        "what languages are available",
        "random gibberish xyz abc",
        "bye"
    ]
    
    for query in test_queries:
        response = get_response(query)
        print(f"\nUser: {query}")
        print(f"Bot : {response}")
        print("-"*50)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_chatbot()
    else:
        run_chatbot()
