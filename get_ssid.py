"""
SSID Helper - Instructions for getting your PocketOption SSID
"""

print("""
🔑 HOW TO GET YOUR POCKETOPTION SSID
=====================================

1. Open PocketOption in your browser and LOG IN
2. Open Developer Tools (F12 or Ctrl+Shift+I)
3. Go to the NETWORK tab
4. Filter by "WS" (WebSocket)
5. Look for messages starting with: 42["auth"
6. Copy the COMPLETE message including brackets

📋 EXAMPLE FORMAT:
42["auth",{"session":"abc123def456","isDemo":1,"uid":12345,"platform":1}]

⚠️  IMPORTANT:
- Copy the ENTIRE string including 42["auth"
- Make sure to include all brackets and quotes
- The session string is unique to your account
- Keep it private - it's like your password!

📝 STEPS AFTER GETTING SSID:
1. Edit config/config.yaml
2. Paste your SSID in the pocketoption.ssid field
3. Run: uv run python test_pocketoption.py
4. If successful, run: uv run src/main.py

🎯 READY TO TEST?
Once you have your SSID, the bot is ready to go!
""")

# Optional: Try to help extract SSID automatically
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    print("\n🤖 ALTERNATIVE: Automatic SSID Extraction")
    print("Would you like to try automatic SSID extraction? (requires Chrome)")
    print("This will open a browser window for you to log in to PocketOption")
    
    response = input("\nTry automatic extraction? (y/n): ").lower().strip()
    
    if response == 'y':
        print("\n🌐 Opening browser... Please log in to PocketOption when it opens")
        print("The script will try to capture your SSID automatically")
        print("⚠️  This is experimental - manual method above is more reliable")
        
        # This would need additional implementation
        print("\n📝 For now, please use the manual method above")
        print("Automatic extraction coming in future update!")
        
except ImportError:
    print("\n💡 TIP: For automatic SSID extraction, install selenium:")
    print("uv add selenium webdriver-manager")