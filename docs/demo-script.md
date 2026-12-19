# Demo Script: Clear Air Window

**Duration**: 3 minutes  
**Format**: Screen recording with voiceover

---

## Shot 1: Introduction (0:00 - 0:30)

**Visual**: Title slide with app logo/name, then transition to problem scenario

**Script**:
> "During winter smog season in North India, cricket captains face a tough question: when is it safe for their team to practice outdoors? Most air quality apps show a single PM2.5 number, but they don't tell you how far away the monitoring station is, or how old that data might be. This lack of transparency leads to poor decisions—either canceling practice unnecessarily, or worse, training in hazardous conditions.
>
> Clear Air Window solves this with data transparency over false precision."

**Key Points**:
- Establish the problem clearly
- Mention target user (cricket captains)
- Tease the solution

---

## Shot 2: Live App Demo (0:30 - 1:30)

### Part A: Homepage & Freshness Panel (0:30 - 0:50)

**Visual**: Browser showing the app on mobile viewport (Chrome DevTools), scroll slowly

**Script**:
> "Here's the app. Right at the top, we show a data freshness legend—fresh means less than an hour old, ageing is 1 to 3 hours, and stale is over 3 hours. This sets expectations immediately.
>
> Below, we see cricket grounds ranked by air quality. Each card shows the current PM2.5 reading, which station it came from, and how far away that station is."

**Actions**:
- Open app in browser
- Point cursor to freshness legend
- Scroll to show ground cards

### Part B: Ground Card Details (0:50 - 1:10)

**Visual**: Zoom in on the top-ranked ground card

**Script**:
> "Look at this card. The station is 2.3 kilometers away, and the data is only 25 minutes old—marked as 'fresh' in green. The confidence score is 87%, which is high.
>
> Notice the recommended practice window: tomorrow morning from 7 to 9 AM, when PM2.5 is expected to be just 55. The plain-language recommendation tells the captain everything they need to know."

**Actions**:
- Hover over staleness badge
- Hover over confidence badge
- Highlight the recommendation text

### Part C: Low Confidence Example (1:10 - 1:30)

**Visual**: Scroll down to a card with medium or low confidence

**Script**:
> "Now look at this ground. The nearest station is 8 kilometers away, and the data is almost 2 hours old—marked 'ageing' in yellow. The confidence is only 44%, medium confidence. We're not hiding that uncertainty. The captain sees clearly that this reading is less reliable.
>
> This transparency helps captains make informed decisions instead of blindly trusting a single number."

**Actions**:
- Point to distance and time
- Point to confidence badge
- Emphasize the visual difference (yellow vs green)

---

## Shot 3: AWS Console Tour (1:30 - 2:30)

### Part A: EventBridge (1:30 - 1:45)

**Visual**: AWS Console showing EventBridge scheduled rule

**Script**:
> "Let's see how this works on AWS. EventBridge triggers our ingest function every 30 minutes. No servers to manage—just a scheduled rule that runs like clockwork."

**Actions**:
- Show rule in EventBridge console
- Highlight schedule expression: `rate(30 minutes)`
- Show rule status: Enabled

### Part B: Lambda Functions (1:45 - 2:00)

**Visual**: Lambda console showing both functions

**Script**:
> "Here are our two Lambda functions. The ingest function fetches data from OpenAQ, calculates distance and confidence, and stores everything in DynamoDB. The API function serves recommendations to the frontend by querying DynamoDB and Open-Meteo.
>
> Both are serverless—they scale automatically and we only pay when they run."

**Actions**:
- Show function list
- Click into ingest function
- Show recent invocations graph
- Quickly show code structure (brief peek)

### Part C: DynamoDB (2:00 - 2:15)

**Visual**: DynamoDB console showing tables and a sample reading

**Script**:
> "DynamoDB stores three tables: grounds, stations, and readings. The readings table has TTL enabled, so old data automatically expires after 24 hours. This keeps storage costs low.
>
> Here's a sample reading—you can see the PM2.5 value, confidence score, and staleness category all stored together."

**Actions**:
- Show table list
- Click into readings_table
- Show TTL setting
- Scan and display one item

### Part D: API Gateway (2:15 - 2:30)

**Visual**: API Gateway console showing HTTP API

**Script**:
> "API Gateway provides the endpoint for our frontend. It's an HTTP API, simpler and cheaper than REST. CORS is enabled so browsers can access it.
>
> And finally, Amplify hosts the React frontend with global CDN distribution."

**Actions**:
- Show API in console
- Show routes (GET /recommendations)
- Briefly show Amplify console (if time permits, otherwise mention it)

---

## Shot 4: Conclusion (2:30 - 3:00)

**Visual**: Back to the app, then transition to closing slide with key stats

**Script**:
> "Clear Air Window demonstrates that better UX comes from honest design. We show data freshness, calculate confidence, and never hide uncertainty. This helps cricket captains make safer decisions for their teams.
>
> The entire system runs on AWS serverless technologies: EventBridge, Lambda, DynamoDB, API Gateway, and Amplify—all within the free tier.
>
> We built this in one weekend for the AWS x WeMakeDevs winter hackathon using Kiro AI. The code is open source under MIT license.
>
> Thank you!"

**Actions**:
- Show app one more time
- Display closing slide with:
  - AWS services used (icons)
  - GitHub repo link
  - MIT license badge
  - "Built with Kiro AI" mention

---

## Technical Notes for Recording

### Browser Setup
- Chrome DevTools mobile viewport (iPhone 12 Pro: 390x844)
- Zoom: 100%
- Clear browser cache before recording
- Use incognito mode to avoid extensions

### Recording Settings
- Resolution: 1920x1080 (Full HD)
- Frame rate: 30 fps
- Format: MP4 (H.264)
- Audio: 128 kbps AAC, clear speech

### Screen Capture Tool Recommendations
- **Windows**: OBS Studio, ShareX
- **Mac**: QuickTime Player, ScreenFlow
- **Cloud**: Loom (easy sharing)

### AWS Console Preparation
- Log into AWS console in advance
- Navigate to each service and have tabs ready
- Clear any personal information (account IDs are OK)
- Use the same region (e.g., us-east-1) consistently

### Fallback Plan
If live AWS demo has issues:
- Use screenshots of AWS console
- Mention "deployed earlier, using screenshots for demo stability"
- Ensure app works with fallback data

### Timing Checkpoints
- 0:30: Transition to app demo
- 1:30: Transition to AWS console
- 2:30: Transition to conclusion
- 3:00: End

### Voiceover Tips
- Speak clearly and at moderate pace
- Emphasize key terms: transparency, confidence, fresh/ageing/stale
- Sound enthusiastic but professional
- Practice 2-3 times before recording
- Use a good microphone (not laptop mic if possible)

### Post-Production
- Add subtle background music (optional)
- Add text overlays for key terms (transparency, confidence scoring)
- Add zoom-in effects on important UI elements
- Fade in/out at start and end
- Final export: 1920x1080, 30fps, MP4

---

## Backup Script (If Technical Issues)

If the live demo fails during recording, use this condensed script focusing on architecture diagrams and screenshots:

> "Clear Air Window helps cricket captains schedule practice during smog season by showing transparent air quality data with confidence scoring. Here's the architecture: [show diagram]. EventBridge triggers Lambda every 30 minutes to ingest OpenAQ data. We calculate confidence based on distance and data age, store in DynamoDB with TTL, and serve via API Gateway. The React frontend displays ranked grounds. All serverless, all within AWS free tier. Built in one weekend with Kiro AI. Thank you!"

(90 seconds with still images)

---

## Checklist Before Recording

- [ ] App deployed and working
- [ ] AWS console logged in with services ready
- [ ] Browser in mobile viewport mode
- [ ] Screen recording software tested
- [ ] Microphone tested
- [ ] Script practiced 2-3 times
- [ ] Timing verified (3:00 or under)
- [ ] Fallback data loaded in app
- [ ] Screenshots captured (backup)
- [ ] Closing slide prepared

---

## After Recording

- [ ] Watch full video for errors
- [ ] Check audio clarity
- [ ] Verify timing (must be ≤ 3:00)
- [ ] Add captions/subtitles (optional but recommended)
- [ ] Export in final format
- [ ] Upload to submission platform
- [ ] Update README with video link
