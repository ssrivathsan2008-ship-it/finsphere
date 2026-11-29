"""
FinSphere AI - Automated High-Resolution Screenshot & Video Walkthrough Generator
Uses Playwright with installed Chrome/Edge to capture crisp, production-grade screenshots
and compiles a high-definition MP4 demo video and animated GIF.
"""

import os
import time
import imageio.v3 as iio
from PIL import Image, ImageDraw, ImageFont

SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "docs", "screenshots")
DEMO_DIR = os.path.join(os.path.dirname(__file__), "docs", "demo")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(DEMO_DIR, exist_ok=True)

MODULES = [
    {
        "name": "01_executive_dashboard",
        "title": "Executive Command Center",
        "subtitle": "Unified Portfolio Net Worth, Cash Flow Waterfall & Budget Utilization",
        "radio_label": "🌐 Command Dashboard"
    },
    {
        "name": "02_personal_finance",
        "title": "Personal Finance Management",
        "subtitle": "Auto-Categorization, Monthly Budget Tracking & Savings Goals Vault",
        "radio_label": "💳 Personal Finance"
    },
    {
        "name": "03_family_finance",
        "title": "Family Finance & Allowance Governance",
        "subtitle": "Parent-Teen Accounts, Spending Limit Gatekeeper & Approval Workflow",
        "radio_label": "👨‍👩‍👧 Family Finance & Approvals"
    },
    {
        "name": "04_business_cashflow",
        "title": "Small Business Treasury & Cash Flow",
        "subtitle": "Receivables/Payables Aging, Inventory Valuation & 30-Day Predictive Forecast",
        "radio_label": "🏢 Small Business & Cash Flow"
    },
    {
        "name": "05_ai_intelligence",
        "title": "AI Financial Intelligence Center",
        "subtitle": "Z-Score Anomaly Detection, Duplicate Billing Audit & 50/30/20 Health Advisor",
        "radio_label": "🤖 AI Financial Intelligence"
    }
]

def capture_screenshots():
    from playwright.sync_api import sync_playwright
    
    print("==> Launching browser for screenshot capture...")
    with sync_playwright() as p:
        # Try chrome first, then msedge
        browser = None
        for channel in ["chrome", "msedge"]:
            try:
                browser = p.chromium.launch(channel=channel, headless=True)
                print(f"    Connected via channel: {channel}")
                break
            except Exception as e:
                print(f"    Could not launch {channel}: {e}")
                
        if not browser:
            raise RuntimeError("Could not launch Chrome or Edge.")
            
        context = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1.5)
        page = context.new_page()
        
        print("==> Navigating to http://localhost:8501 ...")
        page.goto("http://localhost:8501", wait_until="networkidle", timeout=30000)
        time.sleep(3.0)
        
        captured_files = []
        
        for mod in MODULES:
            print(f"==> Capturing {mod['title']}...")
            # Click the radio item in the sidebar
            try:
                # Find label by text
                radio = page.locator(f"text='{mod['radio_label']}'").first
                radio.click()
                time.sleep(2.5)  # allow charts to render
            except Exception as e:
                print(f"    Note navigating to {mod['radio_label']}: {e}")
                
            out_path = os.path.join(SCREENSHOT_DIR, f"{mod['name']}.png")
            page.screenshot(path=out_path, full_page=False)
            captured_files.append((out_path, mod['title'], mod['subtitle']))
            print(f"    Saved: {out_path}")
            
        browser.close()
        return captured_files

def create_title_card(title: str, subtitle: str, width: int = 1920, height: int = 1080) -> Image.Image:
    """Creates a sleek, high-res dark fintech intro title card."""
    img = Image.new("RGB", (width, height), color="#090d16")
    draw = ImageDraw.Draw(img)
    
    # Gradient accent lines
    for i in range(8):
        alpha = int(255 * (1 - i / 8))
        draw.line([(0, 100 + i), (width, 100 + i)], fill="#1e293b", width=1)
        draw.line([(0, height - 100 + i), (width, height - 100 + i)], fill="#1e293b", width=1)
        
    draw.rectangle([(width//2 - 400, height//2 - 180), (width//2 + 400, height//2 + 180)], outline="#38bdf8", width=2)
    
    # Draw texts using default font with fallback scaling
    draw.text((width//2, height//2 - 90), "FINSPHERE AI", fill="#38bdf8", anchor="mm", font_size=56)
    draw.text((width//2, height//2 - 20), title.upper(), fill="#f8fafc", anchor="mm", font_size=42)
    draw.text((width//2, height//2 + 50), subtitle, fill="#94a3b8", anchor="mm", font_size=26)
    draw.text((width//2, height//2 + 120), "PS-FIN-01 HACKATHON SOLUTION", fill="#10b981", anchor="mm", font_size=20)
    
    return img

def add_header_banner(img: Image.Image, title: str, subtitle: str) -> Image.Image:
    """Overlays a clean branding header bar on top of the screenshot."""
    canvas = img.copy().convert("RGB")
    draw = ImageDraw.Draw(canvas)
    
    bar_height = 80
    draw.rectangle([(0, 0), (canvas.width, bar_height)], fill="#0f172a")
    draw.line([(0, bar_height), (canvas.width, bar_height)], fill="#38bdf8", width=3)
    
    draw.text((40, 22), f"FinSphere AI  |  {title}", fill="#f8fafc", font_size=28)
    draw.text((40, 52), subtitle, fill="#94a3b8", font_size=18)
    draw.text((canvas.width - 250, 30), "PS-FIN-01 ECOSYSTEM", fill="#10b981", font_size=16)
    
    return canvas

def generate_video_and_gif(captured_files):
    print("==> Generating Demo Video (MP4) & Animated GIF...")
    video_path = os.path.join(DEMO_DIR, "finsphere_demo_walkthrough.mp4")
    gif_path = os.path.join(DEMO_DIR, "finsphere_demo.gif")
    
    target_w, target_h = 1280, 720
    fps = 20
    video_frames = []
    gif_frames = []
    
    # 1. Opening Intro Card (3 seconds = 60 frames)
    intro_card = create_title_card("Intelligent Financial Ecosystem", "Consolidated Personal, Family & Small-Business Cockpit", target_w, target_h)
    for _ in range(int(fps * 2.5)):
        video_frames.append(intro_card)
    gif_frames.append(intro_card.resize((800, 450), Image.Resampling.LANCZOS))
    
    # 2. Add each captured screen with banner (3 seconds per module = 60 frames each)
    for path, title, subtitle in captured_files:
        raw_img = Image.open(path)
        # Resize to 1280x720 maintaining quality
        resized = raw_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        branded = add_header_banner(resized, title, subtitle)
        
        # Add to video frames
        for _ in range(int(fps * 3.5)):
            video_frames.append(branded)
            
        # Add sample frame to GIF
        gif_frames.append(branded.resize((800, 450), Image.Resampling.LANCZOS))
        
    # 3. Outro Card (2.5 seconds)
    outro_card = create_title_card("Demo Walkthrough Complete", "https://github.com/ssrivathsan2008-ship-it/finsphere", target_w, target_h)
    for _ in range(int(fps * 2.5)):
        video_frames.append(outro_card)
    gif_frames.append(outro_card.resize((800, 450), Image.Resampling.LANCZOS))
    
    # Encode MP4 using imageio
    print(f"==> Encoding MP4 ({len(video_frames)} frames @ {fps} fps)...")
    iio.imwrite(video_path, video_frames, fps=fps, codec="libx264")
    print(f"    Saved Video: {video_path}")
    
    # Encode GIF using Pillow
    print(f"==> Encoding Animated GIF ({len(gif_frames)} frames)...")
    gif_frames[0].save(
        gif_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=2800, # 2.8s per slide
        loop=0
    )
    print(f"    Saved GIF: {gif_path}")
    
    return video_path, gif_path

if __name__ == "__main__":
    screenshots = capture_screenshots()
    generate_video_and_gif(screenshots)
    print("\nALL SCREENSHOTS AND VIDEO ARTIFACTS GENERATED SUCCESSFULLY!")
