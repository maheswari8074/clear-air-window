# Clear Air Window - Demo Script (3 Minutes)

## Opening (20 seconds)

"Hi, I'm [Your Name], and I built **Clear Air Window** for the AWS x WeMakeDevs Winter Hackathon.

If you've ever tried playing cricket in Delhi during winter, you know the smog can be brutal. Captains need to decide: which ground, what time, is practice even safe?

Most air quality apps give you one number with no context. Clear Air Window is different — **it shows you exactly how trustworthy the data is**, so you can make an informed decision."

---

## Live Demo (90 seconds)

### Show the Homepage
"Here's the app running live on AWS S3. No login, no complexity — just open and see recommendations.

Right at the top, we have the **best choice right now** — Talkatora Garden, with good air quality at 42 PM2.5."

### Point to the Map
"Below that is a live **Leaflet map** showing all five cricket grounds in blue and their nearest air quality monitoring stations in red. See this purple line? It shows the distance — 3.3 kilometers from Talkatora to the Lodhi Road station, which reported 1 hour and 11 minutes ago."

### Scroll to Ground Cards
"Each ground card shows:
- **Current PM2.5 reading** — color-coded from green (good) to purple (hazardous)
- **Confidence score** — this is key. We calculate confidence based on how far the station is and how old the data is
- **Station details** — right under the badge, one clear line: 'Station 3.3 km away, reported 1h 11m ago'

If a station hasn't reported in over 24 hours, we skip it and find the next-nearest. No hiding uncertainty."

### Show Forecast Recommendations
"Scroll down and you'll see the **48-hour forecast** for each ground, pulled from Open-Meteo's air quality API. We recommend the best 2-hour practice window — excluding dark hours — and adjust by confidence.

**Important:** there's a disclaimer here: 'Forecast models often underestimate smog, use as a guide only.' We're not pretending to be more accurate than we are."

### Show Warning for Hazardous Conditions
"And if conditions are dangerous, like here at Talkatora — see the red warning bar? 'Current air quality is Hazardous or Very Unhealthy. Avoid outdoor activity.' We prioritize safety."

---

## AWS Architecture (40 seconds)

"Under the hood, this is a fully serverless AWS stack:

- **EventBridge** runs a scheduled rule every 30 minutes
- It triggers a **Lambda function** (Python 3.12) that fetches real-time data from OpenAQ v3 API and stores it in **DynamoDB** — three tables: grounds, stations, and latest readings
- When you load the page, the frontend calls **API Gateway**, which triggers a second Lambda that queries DynamoDB, calls Open-Meteo for forecasts, and ranks grounds by confidence-adjusted air quality
- The React frontend is hosted on **S3** with static website hosting
- The OpenAQ API key is securely stored in **SSM Parameter Store**, never hardcoded
- Everything is defined in a **SAM template** for reproducible infrastructure as code

All of this stays comfortably within AWS free tier — no surprise charges."

---

## Closing (10 seconds)

"**Clear Air Window** isn't just another air quality app. It's about **data transparency over false precision**. Cricket captains deserve to know not just the number, but whether they can trust it.

Thank you!"

---

## Talking Points (Use During Demo or Q&A)

✅ **Data Transparency Philosophy**  
"Most apps show a single PM2.5 number. We show distance, timestamp, confidence score, and staleness label — users see the full picture."

✅ **Confidence Scoring**  
"If the nearest station is 15 km away with 6-hour-old data, we don't pretend it's reliable. The confidence badge and explanation make that clear."

✅ **Station Selection Logic**  
"We query OpenAQ for the nearest PM2.5 monitoring station. If it hasn't reported in 24 hours, we skip it and try the next-nearest. No stale data."

✅ **Forecast Disclaimer**  
"Smog is notoriously hard to predict. We use Open-Meteo's forecast but explicitly tell users: 'Models often underestimate smog, use as a guide only.'"

✅ **Mobile-First Design**  
"Cricket captains check air quality on their phones while traveling to practice. Fast load, clean layout, no unnecessary clicks."

✅ **AWS Free Tier Compliance**  
"EventBridge runs 1,440 times/month, Lambda stays under 1M requests, DynamoDB is on-demand with minimal storage. Everything free-tier eligible."

✅ **Backend Testing**  
"52 unit tests covering distance calculation, staleness categorization, confidence scoring, forecast window selection, and station filtering. All passing."

---

## Demo Tips

🎯 **Show the map interaction**  
Click on a ground marker, then its station marker — judges love interactive elements.

🎯 **Highlight the confidence badge hover/tooltip** (if you add one)  
Or just verbally explain: "This 'High Confidence' badge means the station is close and data is fresh."

🎯 **Point to the summary stats**  
"At the top: 5 grounds monitored, average PM2.5, air quality trend — gives context at a glance."

🎯 **Emphasize real data**  
"This is live data from OpenAQ right now. If you refresh, it updates every 30 minutes."

🎯 **If asked about edge cases**  
"If all stations are stale or APIs fail, we have a fallback sample dataset clearly labeled as demo data."

---

## Fallback Phrases (If Something Goes Wrong)

❌ **If the page doesn't load:**  
"Looks like there's a network issue. Here's a screenshot of the live app — you can see the map, ground cards, and confidence scoring."

❌ **If data looks outdated:**  
"The EventBridge schedule runs every 30 minutes. The data shown here is from [check timestamp]. In production, it refreshes automatically."

❌ **If asked about a feature not built:**  
"That's a great idea for v2. For this hackathon, I focused on core transparency: showing confidence, staleness, and forecast with clear disclaimers."

---

## Questions Judges Might Ask

**Q: Why cricket grounds specifically?**  
A: "Personal experience. I've played cricket in Delhi winters, and smog is a real problem. This app solves a real need for captains choosing practice times."

**Q: How do you calculate confidence?**  
A: "Distance penalty: closer stations score higher. Age penalty: fresher data scores higher. The formula is in `backend/shared/confidence.py` with full unit tests."

**Q: What if the nearest station is 50 km away?**  
A: "OpenAQ search radius is 25 km. If no station is found, we show 'No nearby stations' — again, transparency over fake precision."

**Q: How do you handle API rate limits?**  
A: "OpenAQ free tier is generous. EventBridge runs every 30 minutes, so 1,440 requests/month — well under limits. If we hit a rate limit, Lambda logs the error and retries next cycle."

**Q: What about historical trends?**  
A: "Great feature for v2. Right now, DynamoDB has TTL on old readings to save storage and stay free-tier. For a hackathon MVP, real-time + 48h forecast is the focus."

**Q: Why not use Amplify for hosting?**  
A: "S3 static website hosting is simpler, faster to deploy, and more cost-effective. No build pipeline needed for a hackathon deadline."

**Q: How did you use AI tools?**  
A: "GitHub Copilot for boilerplate, Kiro AI IDE for architecture planning and test generation. Full disclosure in the writeup: AI sped up development but I reviewed and tested every line."

---

## Power Statement (End on This)

"**Clear Air Window** is about making better decisions with honest data. We don't hide uncertainty — we surface it. That's what makes this app useful, and that's what I'm proud of building in 48 hours with AWS."

---

## Timing Breakdown

| Section | Duration | Cumulative |
|---------|----------|------------|
| Opening | 20s | 0:20 |
| Live Demo | 90s | 1:50 |
| AWS Architecture | 40s | 2:30 |
| Closing | 10s | 2:40 |
| **Buffer** | 20s | **3:00** |

---

## Final Checklist Before Recording

✅ Open the live app: http://clearairwindow-frontend.s3-website.ap-south-1.amazonaws.com  
✅ Check data is recent (< 30 min old)  
✅ Test map interaction (click markers)  
✅ Have architecture diagram open in another tab  
✅ Practice once with a timer  
✅ Record in a quiet space, good lighting  
✅ Smile, speak clearly, show confidence!

---

Good luck! You've built something genuinely useful and technically solid. Let that shine through. 🚀
