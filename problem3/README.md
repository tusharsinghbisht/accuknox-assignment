# Problem Statement 3

## Q1. One link of your project you built that you're proud of.

**Answer:**

**Servelogy** - https://github.com/tusharsinghbisht/servelogy

A SaaS product that turns an app's screenshots and text (app name, description, per-screen
titles and captions) into a ready-to-publish promotional video. I built it solo in July-August 2022,
while I was in 10th grade, before AI-assisted coding tools were around.

**Stack:** Python, Flask, MongoDB, MoviePy/FFmpeg, Razorpay (payments), JWT auth.

I have built much more complex projects since the time I got into college, but this one is still my favourite. It's not my best project, but it's the one I'm proudest of.

---

## Q2. 3 lines on why it's hard.

**Answer:**

1. I wrote my own video engine on top of MoviePy. Every screenshot, phone-mockup frame and caption is a separate timed layer with its own animation (slide in, settle, drift, fade). All of it is worked out from time-based position functions and composited over a template with audio. There's no drag-and-drop editor underneath.
2. Users upload screenshots of any size and text of any length, so the engine resizes screenshots to fit a device frame, wraps text into fixed caption boxes, and keeps the layout consistent across a 36-second timeline.
3. I built signup with email verification and password reset, JWT sessions, monthly and yearly subscriptions plus a 7-day free trial on Razorpay, file uploads, and admin routes. I did it alone at 15, learning each piece from documentation.
