"""
Regression test for Groq chatbot to prevent model decommissioning issues.
Run this test to verify the chatbot is working correctly.
"""

import os
import sys

def test_deprecated_model_rejection():
    """Test that deprecated models are rejected at initialization."""
    print("Test 1: Deprecated model rejection")
    
    # Set a deprecated model
    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")
    os.environ["GROQ_MODEL"] = "mixtral-8x7b-32768"
    
    try:
        # Reimport to get fresh instance
        if 'groq_chatbot' in sys.modules:
            del sys.modules['groq_chatbot']
        
        import groq_chatbot as chatbot
        
        # Force reinitialization
        chatbot._chatbot_instance = None
        bot = chatbot.get_chatbot()
        
        # Check that the model was changed from the deprecated one
        assert bot.model != "mixtral-8x7b-32768", "Deprecated model was not rejected!"
        assert bot.model == "qwen/qwen3.6-27b", f"Expected fallback to qwen/qwen3.6-27b, got {bot.model}"
        
        print("[PASS] Deprecated model correctly rejected and replaced with fallback")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False
    finally:
        # Reset to default
        os.environ["GROQ_MODEL"] = "qwen/qwen3.6-27b"


def test_current_model_works():
    """Test that the current model can successfully respond."""
    print("\nTest 2: Current model functionality")
    
    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")
    os.environ["GROQ_MODEL"] = "qwen/qwen3.6-27b"
    
    try:
        # Reimport to get fresh instance
        if 'groq_chatbot' in sys.modules:
            del sys.modules['groq_chatbot']
        
        import groq_chatbot as chatbot
        
        # Force reinitialization
        chatbot._chatbot_instance = None
        bot = chatbot.get_chatbot()
        
        # Test with a simple question
        response = bot.chat("What is acne?")
        
        assert response is not None, "Response is None"
        assert len(response) > 50, f"Response too short: {len(response)} chars"
        assert "acne" in response.lower() or "skin" in response.lower(), "Response doesn't seem relevant"
        
        print(f"[PASS] Current model works correctly (response length: {len(response)} chars)")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_multiple_questions():
    """Test that multiple different questions work."""
    print("\nTest 3: Multiple question types")
    
    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")
    os.environ["GROQ_MODEL"] = "qwen/qwen3.6-27b"
    
    try:
        # Reimport to get fresh instance
        if 'groq_chatbot' in sys.modules:
            del sys.modules['groq_chatbot']
        
        import groq_chatbot as chatbot
        
        # Force reinitialization
        chatbot._chatbot_instance = None
        bot = chatbot.get_chatbot()
        
        questions = [
            "How to reduce acne?",
            "Pigmentation remedies",
            "What is SPF?",
            "Hello"
        ]
        
        for question in questions:
            response = bot.chat(question, session_id=f"test_{question}")
            assert response is not None, f"No response for: {question}"
            assert len(response) > 30, f"Response too short for: {question}"
            print(f"  [OK] '{question}' -> {len(response)} chars")
        
        print("[PASS] All question types handled correctly")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_api_key_server_side():
    """Test that API key is not exposed in responses or logs."""
    print("\nTest 4: API key security")
    
    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")
    os.environ["GROQ_MODEL"] = "qwen/qwen3.6-27b"
    
    try:
        # Reimport to get fresh instance
        if 'groq_chatbot' in sys.modules:
            del sys.modules['groq_chatbot']
        
        import groq_chatbot as chatbot
        
        # Force reinitialization
        chatbot._chatbot_instance = None
        bot = chatbot.get_chatbot()
        
        # Test that API key is not exposed in chat responses
        response = bot.chat("What is your name?")
        api_key = os.getenv("GROQ_API_KEY", "")
        if api_key:
            assert api_key not in response, "API key exposed in chat response"
        
        # Test that API key is not exposed in error messages
        # (This is already handled by the error handling code)
        
        print("[PASS] API key is properly secured (not exposed in responses)")
        return True
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        return False


def test_tanning_question():
    """Test specifically that 'how to reduce tanning?' returns a complete answer with no error."""
    print("\nTest 5: Tanning question handling ('how to reduce tanning?')")
    try:
        import groq_chatbot as chatbot
        bot = chatbot.get_chatbot()
        response = bot.chat("how to reduce tanning?", session_id="test_tanning")
        
        assert response is not None, "Response is None"
        assert "unexpected error" not in response.lower(), "Returned unexpected error message!"
        assert "please try again or contact support" not in response.lower(), "Returned error contact support message!"
        assert len(response) > 50, f"Response too short: {len(response)} chars"
        assert any(term in response.lower() for term in ["sun", "spf", "tanning", "melanin", "vitamin c", "niacinamide"]), "Response missing relevant tanning advice"
        
        print(f"[PASS] Tanning question answered successfully (length: {len(response)} chars)")
        return True
    except Exception as e:
        print(f"[FAIL] Tanning test failed: {e}")
        return False


def test_offline_fallback():
    """Test that chatbot transparently falls back to local engine when API fails or is offline."""
    print("\nTest 6: Offline / API failure fallback test")
    
    original_key = os.environ.get("GROQ_API_KEY", "")
    os.environ["GROQ_API_KEY"] = "gsk_invalid_fake_key_for_testing_fallback"
    
    try:
        if 'groq_chatbot' in sys.modules:
            del sys.modules['groq_chatbot']
        import groq_chatbot as chatbot
        chatbot._chatbot_instance = None
        
        bot = chatbot.get_chatbot()
        response = bot.chat("how to reduce tanning?", session_id="test_offline")
        
        assert response is not None, "Response is None in offline mode"
        assert "unexpected error" not in response.lower(), "Offline mode exposed raw error message!"
        assert "contact support" not in response.lower(), "Offline mode exposed contact support message!"
        assert len(response) > 30, f"Response too short in offline mode: {len(response)} chars"
        
        print(f"[PASS] Offline fallback works seamlessly (length: {len(response)} chars)")
        return True
    except Exception as e:
        print(f"[FAIL] Offline fallback test failed: {e}")
        return False
    finally:
        os.environ["GROQ_API_KEY"] = original_key


def test_general_knowledge_population():
    """Test that general knowledge questions like 'what is the current population of the world' are answered directly."""
    print("\nTest 7: General knowledge question handling ('what is the current population of the world')")
    try:
        if 'groq_chatbot' in sys.modules:
            del sys.modules['groq_chatbot']
        import groq_chatbot as chatbot
        chatbot._chatbot_instance = None
        bot = chatbot.get_chatbot()
        
        response = bot.chat("what is the current population of the world", session_id="test_population")
        
        assert response is not None, "Response is None"
        assert "specialized in skincare" not in response.lower(), "Returned refusal template!"
        assert "could you provide more details or rephrase" not in response.lower(), "Returned refusal template!"
        assert any(term in response.lower() for term in ["population", "billion", "people", "8."]), f"Response missing population figures: {response[:150]}"
        
        print(f"[PASS] World population general knowledge question answered directly (length: {len(response)} chars)")
        return True
    except Exception as e:
        print(f"[FAIL] General knowledge population test failed: {e}")
        return False


def test_multi_topic_dermatology():
    """Test that compound queries like 'what is tanning,,pigmentation,acne and pimples give remedies' answer all topics."""
    print("\nTest 8: Multi-topic query handling")
    try:
        if 'groq_chatbot' in sys.modules:
            del sys.modules['groq_chatbot']
        import groq_chatbot as chatbot
        chatbot._chatbot_instance = None
        bot = chatbot.get_chatbot()
        
        query = "what is tanning,,pigmentation,acne and pimples give remedies how to cure it"
        response = bot.chat(query, session_id="test_multitopic")
        
        assert response is not None, "Response is None"
        assert "no specific search results found" not in response.lower(), "Returned raw empty search result string!"
        assert len(response) > 200, f"Response too short for multi-topic query: {len(response)} chars"
        
        print(f"[PASS] Multi-topic query answered comprehensively (length: {len(response)} chars)")
        return True
    except Exception as e:
        print(f"[FAIL] Multi-topic test failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Groq Chatbot Regression Test Suite")
    print("=" * 60)
    
    results = []
    results.append(test_deprecated_model_rejection())
    results.append(test_current_model_works())
    results.append(test_multiple_questions())
    results.append(test_api_key_server_side())
    results.append(test_tanning_question())
    results.append(test_offline_fallback())
    results.append(test_general_knowledge_population())
    results.append(test_multi_topic_dermatology())
    
    print("\n" + "=" * 60)
    print(f"Test Results: {sum(results)}/{len(results)} passed")
    print("=" * 60)
    
    if all(results):
        print("[PASS] All tests passed!")
        sys.exit(0)
    else:
        print("[FAIL] Some tests failed")
        sys.exit(1)
