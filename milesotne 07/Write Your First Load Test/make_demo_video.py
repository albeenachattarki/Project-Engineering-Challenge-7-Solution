from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess

ROOT = Path(__file__).parent
FRAMES = ROOT / "demo_frames"
FRAMES.mkdir(exist_ok=True)
W, H = 1920, 1080
BG = (10, 15, 28)
PANEL = (20, 29, 49)
TEXT = (235, 241, 250)
MUTED = (163, 177, 200)
ACCENT = (88, 200, 170)
YELLOW = (246, 196, 92)

font_paths = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
]
bold_paths = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
]
def font(size, bold=False):
    for p in (bold_paths if bold else font_paths):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(text, width=80):
    words = text.split()
    lines, line = [], ""
    for word in words:
        if len(line) + len(word) + 1 > width:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    if line:
        lines.append(line)
    return lines

def make_frame(index, title, subtitle, blocks):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 90), fill=(16, 24, 42))
    d.text((70, 26), "MOVIE QUOTE VAULT  /  CHALLENGE 7", font=font(30, True), fill=ACCENT)
    d.text((W-150, 28), f"{index:02d}/08", font=font(28, True), fill=MUTED)
    d.text((70, 145), title, font=font(60, True), fill=TEXT)
    d.text((70, 225), subtitle, font=font(30), fill=MUTED)
    y = 330
    for heading, body in blocks:
        d.rounded_rectangle((70, y, W-70, y+190), radius=18, fill=PANEL, outline=(42, 60, 88), width=2)
        d.text((105, y+28), heading, font=font(32, True), fill=YELLOW)
        yy = y + 82
        for line in wrap(body, 105):
            d.text((105, yy), line, font=font(27), fill=TEXT)
            yy += 40
        y += 225
    img.save(FRAMES / f"frame-{index:02d}.png")

slides = [
    ("Load-test evidence", "A reproducible demonstration of the Challenge 7 submission", [("Scope", "Compare the unpaginated and paginated quote endpoints and exercise the favorites endpoint."), ("Test", "50 virtual users distributed across three scenarios during a 30-second phase.")]),
    ("Manual test: unpaginated quotes", "GET http://localhost:3001/api/quotes/unpaginated", [("Observed", "HTTP 200. The endpoint returned all 1,000 quote records."), ("Performance note", "The response explicitly used Transfer-Encoding: chunked and did not expose Content-Length.")]),
    ("Manual test: paginated quotes", "GET /api/quotes?page=1&limit=20", [("Observed", "HTTP 200 with 20 records, total 1,000, and currentPage 1."), ("Bug documented", "The API reported totalPages 51; 1,000 records at 20 per page require 50 pages.")]),
    ("Manual test: favorites", "POST /api/favorites with { quoteId: 1 }", [("Observed", "HTTP 200 and a successful favorite response."), ("Bug documented", "The route performs a synchronous 50 ms busy wait and validates no input.")]),
    ("Artillery configuration", "load-test.yml", [("Phase", "50 virtual users over 30 seconds using arrivalCount: 50."), ("Scenarios", "Unpaginated GET, paginated GET, and favorites POST with generated quote IDs."), ("Support", "load-test-processor.cjs supplies a random valid quote ID for each POST.")]),
    ("Measured results", "Artillery 2.0.33 local baseline", [("Overall", "50 requests, 50 successful responses, 0 failed virtual users, 0% error rate."), ("Latency", "Overall median 1 ms; overall p95 50.9 ms; aggregate request rate approximately 2 requests per second.")]),
    ("Endpoint comparison", "What the metrics mean", [("GET paths", "Unpaginated median 1 ms / p95 2 ms; paginated median 1 ms / p95 2 ms."), ("POST path", "Favorites median 50.9 ms / p95 50.9 ms, matching the blocking delay."), ("Design conclusion", "Pagination remains the scalable choice because it transfers 20 records instead of 1,000.")]),
    ("Interpretation and submission", "p95 captures the slow tail of user experience", [("Meaning", "95% of requests completed at or below p95; the slowest 5% are above it."), ("Included", "load-test.yml, LOAD_TEST.md, Changes.md, and the runnable processor file."), ("Result", "The report records the manual checks, metrics, comparison, and five injected issues.")]),
]
for index, args in enumerate(slides, start=1):
    make_frame(index, *args)

subprocess.run([
    "ffmpeg", "-y", "-framerate", "1/15", "-i", str(FRAMES / "frame-%02d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    str(ROOT / "challenge-7-demo.mp4")
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(ROOT / "challenge-7-demo.mp4")
