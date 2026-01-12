"""
Setup script to configure API keys for LumenTOR
Run this to set up your API keys
"""

import os

def setup_api_keys():
    """Set up API keys"""
    print("=" * 50)
    print("LumenTOR API Keys Setup")
    print("=" * 50)
    
    # Check if keys are already set
    google_key = os.environ.get('GOOGLE_VISION_API_KEY', '')
    gemini_key = os.environ.get('GEMINI_API_KEY', '')
    
    if google_key:
        print("✅ Google Vision API Key: SET")
    else:
        print("❌ Google Vision API Key: NOT SET")
    
    if gemini_key:
        print("✅ Gemini API Key: SET")
    else:
        print("❌ Gemini API Key: NOT SET")
    
    print("\nTo set API keys permanently, add them to your environment variables:")
    print("  Windows PowerShell:")
    print('    $env:GOOGLE_VISION_API_KEY="your_key_here"')
    print('    $env:GEMINI_API_KEY="your_key_here"')
    print("\n  Or set them in system environment variables")
    print("\n  Or create a .env file in the project root with:")
    print("    GOOGLE_VISION_API_KEY=your_key_here")
    print("    GEMINI_API_KEY=your_key_here")
    
    # Test vision analyzer
    print("\n" + "=" * 50)
    print("Testing Vision Analyzer...")
    print("=" * 50)
    
    try:
        from cv_analyzer import vision_analyzer
        print(f"✅ Vision Analyzer initialized")
        print(f"   Google Vision: {vision_analyzer.use_google_vision}")
        print(f"   Gemini: {vision_analyzer.use_gemini}")
        
        if vision_analyzer.use_google_vision or vision_analyzer.use_gemini:
            print("\n🎉 Vision analysis is ready to use!")
        else:
            print("\n⚠️  No vision API keys detected. Image analysis will use fallback mode.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == '__main__':
    setup_api_keys()
